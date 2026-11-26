# -*- coding: utf-8 -*-
"""Isolated workset assignment engine. No selection, UI, or global view writes."""
from Autodesk.Revit import DB
from System import Int32


class MatchError(Exception):
    pass


def id_number(element_id):
    # ElementId became 64-bit in Revit 2024; WorksetId remains Int32.
    try:
        return int(element_id.Value)
    except AttributeError:
        return int(element_id.IntegerValue)


def same_id(a, b):
    return id_number(a) == id_number(b)


def validate_document(doc):
    if doc is None or not doc.IsValidObject or doc.IsFamilyDocument or doc.IsLinked:
        raise MatchError('Open a workshared project document.')
    if not doc.IsWorkshared:
        raise MatchError('This project is not workshared.')
    if doc.IsReadOnly or doc.IsModifiable:
        raise MatchError('The document is read-only or another edit is in progress.')


def validate_element(doc, element):
    if element is None or not element.IsValidObject or not element.Document.Equals(doc):
        raise MatchError('Element is missing or belongs to another document.')
    if isinstance(element, (DB.ElementType, DB.RevitLinkInstance, DB.Group, DB.AssemblyInstance)):
        raise MatchError('Types, links, groups and assemblies are not supported.')
    if element.Category is None or element.Category.CategoryType != DB.CategoryType.Model or element.ViewSpecific:
        raise MatchError('Select a model element, not a view-specific element.')
    if not same_id(element.GroupId, DB.ElementId.InvalidElementId):
        raise MatchError('Grouped elements are not supported.')
    if not same_id(element.AssemblyInstanceId, DB.ElementId.InvalidElementId):
        raise MatchError('Assembly members are not supported.')


def user_workset(doc, workset_id):
    ws = doc.GetWorksetTable().GetWorkset(workset_id)
    if ws is None or ws.Kind != DB.WorksetKind.UserWorkset:
        raise MatchError('Only user worksets are supported.')
    if not ws.IsOpen:
        raise MatchError('The workset is closed.')
    return ws


def source_workset(doc, source_id):
    validate_document(doc)
    source = doc.GetElement(source_id)
    validate_element(doc, source)
    return user_workset(doc, source.WorksetId).Id


def plan_target(doc, element_id, source_id, destination):
    element = doc.GetElement(element_id)
    validate_element(doc, element)
    if same_id(element_id, source_id) or element.WorksetId.IntegerValue == destination.IntegerValue:
        return None  # no-op, never writes the reference
    user_workset(doc, element.WorksetId)
    if element.Pinned:
        raise MatchError('Pinned elements are not supported.')
    parameter = element.get_Parameter(DB.BuiltInParameter.ELEM_PARTITION_PARAM)
    if parameter is None or parameter.IsReadOnly or parameter.StorageType != DB.StorageType.Integer:
        raise MatchError('The workset parameter is not writable.')
    if Worksharing_status(doc, element_id) == DB.CheckoutStatus.OwnedByOtherUser:
        raise MatchError('Element is owned by another user.')
    return parameter


def Worksharing_status(doc, element_id):
    # Local advisory check; the transaction/Commit remains authoritative.
    return DB.WorksharingUtils.GetCheckoutStatus(doc, element_id)


def apply_match(doc, source_id, destination, target_ids):
    """Return (changed count, skipped reasons). Valid targets commit as one batch.

    Any write failure rolls back the batch; never retries or checks out worksets.
    """
    validate_document(doc)
    current = source_workset(doc, source_id)
    if current.IntegerValue != destination.IntegerValue:
        raise MatchError('The reference workset changed. Restart Match Workset.')
    user_workset(doc, destination)
    seen, eligible, skipped = set(), [], []
    for element_id in target_ids:
        key = id_number(element_id)
        if key in seen:
            continue
        seen.add(key)
        try:
            if plan_target(doc, element_id, source_id, destination) is not None:
                eligible.append(element_id)
        except Exception as ex:
            skipped.append('Element {0}: {1}'.format(key, ex))
    if not eligible:
        return 0, skipped
    tx = DB.Transaction(doc, 'Match Workset')
    try:
        if tx.Start() != DB.TransactionStatus.Started:
            raise MatchError('Could not start the transaction.')
        options = tx.GetFailureHandlingOptions()
        options.SetClearAfterRollback(True)
        options.SetForcedModalHandling(True)
        tx.SetFailureHandlingOptions(options)
        changed = []
        # Repeat all checks immediately before writing. A stale batch is rejected.
        source = doc.GetElement(source_id)
        validate_element(doc, source)
        if source.WorksetId.IntegerValue != destination.IntegerValue:
            raise MatchError('The reference workset changed.')
        user_workset(doc, destination)
        for element_id in eligible:
            parameter = plan_target(doc, element_id, source_id, destination)
            if parameter is None:
                continue
            if not parameter.Set(Int32(destination.IntegerValue)):
                raise MatchError('Revit rejected element {0}.'.format(id_number(element_id)))
            changed.append(element_id)
        doc.Regenerate()
        for element_id in changed:
            element = doc.GetElement(element_id)
            if element is None or element.WorksetId.IntegerValue != destination.IntegerValue:
                raise MatchError('Workset verification failed before commit.')
        if not changed:
            if tx.RollBack() != DB.TransactionStatus.RolledBack:
                raise MatchError('Could not close an empty transaction safely.')
            return 0, skipped
        result = tx.Commit()
        if result != DB.TransactionStatus.Committed:
            raise MatchError('Assignment was not confirmed: {0}. Check Revit before retrying.'.format(result))
        for element_id in changed:
            element = doc.GetElement(element_id)
            if element is None or element.WorksetId.IntegerValue != destination.IntegerValue:
                raise MatchError('Post-commit verification failed. Review the model or use Undo; no retry was made.')
        return len(changed), skipped
    except Exception:
        if tx.GetStatus() == DB.TransactionStatus.Started:
            if tx.RollBack() != DB.TransactionStatus.RolledBack:
                raise MatchError('Rollback was not confirmed. Check the model before retrying.')
        raise
    finally:
        if tx.GetStatus() != DB.TransactionStatus.Pending:
            tx.Dispose()
