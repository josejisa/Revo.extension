# -*- coding: utf-8 -*-
__title__ = 'Match\nWorkset'
__doc__ = 'Copy a source workset to multiple targets. Finish applies the batch. Preselected elements are targets. Shift-click: match by rectangle.'

import os
import sys

from Autodesk.Revit import DB
from Autodesk.Revit.UI.Selection import ISelectionFilter, ObjectType
from Autodesk.Revit.Exceptions import OperationCanceledException
import pyrevit
from pyrevit import forms, revit, script
_bundle_path = os.path.dirname(os.path.abspath(__file__))
if _bundle_path not in sys.path:
    sys.path.insert(0, _bundle_path)
from revo_match_workset_engine import MatchError, apply_match, id_number, source_workset, validate_document


class HostModelFilter(ISelectionFilter):
    def AllowElement(self, element):
        return (element is not None and not isinstance(element, (DB.RevitLinkInstance, DB.ElementType))
                and element.Category is not None and element.Category.CategoryType == DB.CategoryType.Model
                and not element.ViewSpecific)

    def AllowReference(self, reference, position):
        return False


def alert(message):
    forms.alert(message, title='Revo - Match Workset')


def report_skipped(skipped):
    if skipped:
        # Complete diagnostics remain available in the pyRevit output/log.
        logger = script.get_logger()
        for reason in skipped:
            logger.warning(reason)
        lines = skipped[:12]
        if len(skipped) > 12:
            lines.append('... {0} more. See the pyRevit log.'.format(len(skipped) - 12))
        alert('Skipped {0} element(s).\n\n{1}'.format(len(skipped), '\n'.join(lines)))


def pick(uidoc, prompt):
    ref = uidoc.Selection.PickObject(ObjectType.Element, HostModelFilter(), prompt)
    return ref.ElementId


def pick_targets(uidoc, prompt):
    # Native multi-pick returns references only after Revit completes selection.
    # No transaction or write is opened during selection; cancellation propagates.
    refs = uidoc.Selection.PickObjects(ObjectType.Element, HostModelFilter(), prompt)
    return [ref.ElementId for ref in refs]


def rectangle_mode_requested():
    # Native pyRevit alternate mode; no keyboard hooks or persistent settings.
    params = getattr(pyrevit, 'EXEC_PARAMS', None)
    return bool(getattr(params, 'config_mode', globals().get('__shiftclick__', False)))


def pick_rectangle(uidoc, prompt):
    # Native API returns Elements, not References; never rewrite the selection.
    elements = uidoc.Selection.PickElementsByRectangle(HostModelFilter(), prompt)
    return [element.Id for element in elements]


def assert_context(doc, view_id):
    active = revit.uidoc
    if active is None or not active.Document.Equals(doc) or id_number(active.ActiveView.Id) != view_id:
        raise MatchError('The active document or view changed. Restart Match Workset.')
    validate_document(doc)


def main():
    uidoc = revit.uidoc
    doc = uidoc.Document if uidoc is not None else None
    try:
        validate_document(doc)
        if uidoc.ActiveView is None or uidoc.ActiveView.IsTemplate or uidoc.ActiveView.ViewType not in (
            DB.ViewType.FloorPlan, DB.ViewType.CeilingPlan, DB.ViewType.Elevation,
            DB.ViewType.ThreeD, DB.ViewType.Section, DB.ViewType.Detail,
            DB.ViewType.AreaPlan, DB.ViewType.EngineeringPlan):
            raise MatchError('Switch to a graphical model view.')
        view_id = id_number(uidoc.ActiveView.Id)
        # Capture the original selection before asking for the reference.
        targets = list(uidoc.Selection.GetElementIds())
        rectangle_mode = rectangle_mode_requested()
        if targets:
            source_prompt = ('{0} preselected target(s) will receive the workset. '
                             'Pick SOURCE (correct workset). Esc cancels.').format(len(targets))
        else:
            source_prompt = 'Step 1/2: Pick SOURCE (correct workset to copy). Esc cancels.'
        source_id = pick(uidoc, source_prompt)
        assert_context(doc, view_id)
        destination = source_workset(doc, source_id)
        if targets:
            changed, skipped = apply_match(doc, source_id, destination, targets)
            report_skipped(skipped)
            return
        workset_name = doc.GetWorksetTable().GetWorkset(destination).Name
        if not rectangle_mode:
            target_prompt = u'Step 2/2: Select TARGETS for [{0}]. Keep Multiple checked; Finish applies, Esc cancels.'.format(workset_name)
            assert_context(doc, view_id)
            target_ids = pick_targets(uidoc, target_prompt)
            assert_context(doc, view_id)
            if target_ids:
                changed, skipped = apply_match(doc, source_id, destination, target_ids)
                report_skipped(skipped)
            return
        target_prompt = u'Step 2/2: Drag rectangle over TARGETS to receive [{0}]. Esc finishes.'.format(workset_name)
        while True:
            assert_context(doc, view_id)
            target_ids = pick_rectangle(uidoc, target_prompt)
            assert_context(doc, view_id)
            if not target_ids:
                continue
            changed, skipped = apply_match(doc, source_id, destination, target_ids)
            report_skipped(skipped)
    except OperationCanceledException:
        # Multi-pick cancellation writes nothing. Earlier committed rectangles remain undoable.
        return
    except Exception as ex:
        script.get_logger().error(str(ex))
        alert(str(ex))


if __name__ == '__main__':
    main()
