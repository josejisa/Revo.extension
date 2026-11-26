"""Offline CPython checks with fake Revit API. Not runtime certification."""
import ast
import hashlib
import importlib.util
import sys
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUNDLE = ROOT / 'Revo.tab/Workset.panel/MatchWorkset.pushbutton'

class Id:
    def __init__(self, value): self.Value = self.IntegerValue = value
class LegacyId:
    def __init__(self, value): self.IntegerValue = value
class ElementType: pass
class RevitLinkInstance: pass
class Group: pass
class AssemblyInstance: pass
class Status:
    Started, Committed, RolledBack, Pending = range(4)
class Options:
    def SetClearAfterRollback(self, value): pass
    def SetForcedModalHandling(self, value): pass
class Transaction:
    def __init__(self, doc, name): self.doc, self.status = doc, None
    def Start(self):
        self.snapshot = {k: e.WorksetId for k,e in self.doc.elements.items()}
        self.doc.started += 1
        self.status = Status.Started
        return self.status
    def GetFailureHandlingOptions(self): return Options()
    def SetFailureHandlingOptions(self, options): pass
    def GetStatus(self): return self.status
    def Commit(self):
        if self.doc.fail_commit:
            self.RollBack()
            return self.status
        self.doc.commits += 1
        self.status = Status.Committed
        return self.status
    def RollBack(self):
        for k,v in self.snapshot.items(): self.doc.elements[k].WorksetId = v
        self.doc.rollbacks += 1
        self.status = Status.RolledBack
        return self.status
    def Dispose(self): pass
class Parameter:
    StorageType = 'int'
    IsReadOnly = False
    def __init__(self, element): self.element = element
    def Set(self, value):
        self.element.writes += 1
        if self.element.fail: return False
        self.element.WorksetId = Id(value)
        return True
class Element:
    IsValidObject, ViewSpecific, Pinned = True, False, False
    GroupId, AssemblyInstanceId = Id(-1), Id(-1)
    Category = types.SimpleNamespace(CategoryType='model')
    def __init__(self, doc, k, ws):
        self.Document, self.Id, self.WorksetId = doc, Id(k), Id(ws)
        self.writes, self.fail, self.owner = 0, False, 'mine'
        self.param = Parameter(self)
    def get_Parameter(self, param): return self.param
class Doc:
    IsValidObject, IsFamilyDocument, IsLinked = True, False, False
    IsWorkshared, IsReadOnly, IsModifiable = True, False, False
    def __init__(self):
        self.elements = {k: Element(self,k,w) for k,w in [(1,10),(2,20),(3,30),(4,10)]}
        self.worksets = {k: types.SimpleNamespace(Id=Id(k), Kind='user', IsOpen=True) for k in [10,20,30]}
        self.started = self.commits = self.rollbacks = 0
        self.fail_commit = False
    def Equals(self, other): return self is other
    def GetElement(self, id): return self.elements.get(id.IntegerValue)
    def GetWorksetTable(self): return self
    def GetWorkset(self, id): return self.worksets.get(id.IntegerValue)
    def Regenerate(self): pass

DB = types.SimpleNamespace(ElementType=ElementType,RevitLinkInstance=RevitLinkInstance,Group=Group,
    AssemblyInstance=AssemblyInstance,ElementId=types.SimpleNamespace(InvalidElementId=Id(-1)),
    CategoryType=types.SimpleNamespace(Model='model'), WorksetKind=types.SimpleNamespace(UserWorkset='user'),
    BuiltInParameter=types.SimpleNamespace(ELEM_PARTITION_PARAM='workset'),StorageType=types.SimpleNamespace(Integer='int'),
    CheckoutStatus=types.SimpleNamespace(OwnedByOtherUser='other'),
    WorksharingUtils=types.SimpleNamespace(GetCheckoutStatus=lambda doc,id:doc.GetElement(id).owner),
    Transaction=Transaction,TransactionStatus=Status)
sys.modules['Autodesk'] = types.ModuleType('Autodesk')
rev = types.ModuleType('Autodesk.Revit'); rev.DB=DB
sys.modules['Autodesk.Revit']=rev
system=types.ModuleType('System'); system.Int32=int; sys.modules['System']=system
spec=importlib.util.spec_from_file_location('engine',BUNDLE/'revo_match_workset_engine.py')
engine=importlib.util.module_from_spec(spec); spec.loader.exec_module(engine)

class TestMatch(unittest.TestCase):
    def setUp(self): self.doc=Doc()
    def apply(self, *ids): return engine.apply_match(self.doc,Id(1),Id(10),[Id(k) for k in ids])
    def test_legacy_and_64_bit_identity(self):
        self.assertEqual(engine.id_number(LegacyId(2)),2)
        self.assertEqual(engine.id_number(Id(2**40)),2**40)
    def test_batch_dedup_and_reference_protected(self):
        self.assertEqual(self.apply(1,2,2,3,4),(2,[]))
        self.assertEqual(self.doc.commits,1)
        self.assertEqual([e.writes for e in self.doc.elements.values()],[0,1,1,0])
    def test_continuous_separate_transactions(self):
        self.apply(2); self.apply(3); self.assertEqual(self.doc.commits,2)
    def test_noop_no_transaction(self):
        self.assertEqual(self.apply(1,4),(0,[])); self.assertEqual(self.doc.started,0)
    def test_skips_ineligible(self):
        self.doc.elements[2].Pinned=True; self.doc.elements[3].owner='other'
        count,errors=self.apply(2,3,99); self.assertEqual((count,len(errors)),(0,3)); self.assertEqual(self.doc.started,0)
    def test_partial_eligibility(self):
        self.doc.elements[2].GroupId=Id(90)
        count,errors=self.apply(2,3); self.assertEqual((count,len(errors)),(1,1)); self.assertEqual(self.doc.elements[2].WorksetId.IntegerValue,20)
    def test_readonly_parameter_and_assembly(self):
        self.doc.elements[2].param.IsReadOnly=True; self.doc.elements[3].AssemblyInstanceId=Id(90)
        self.assertEqual(len(self.apply(2,3)[1]),2)
    def test_write_failure_rolls_back(self):
        self.doc.elements[3].fail=True
        with self.assertRaises(engine.MatchError): self.apply(2,3)
        self.assertEqual(self.doc.elements[2].WorksetId.IntegerValue,20); self.assertEqual(self.doc.rollbacks,1)
    def test_commit_failure(self):
        self.doc.fail_commit=True
        with self.assertRaises(engine.MatchError): self.apply(2)
        self.assertEqual(self.doc.elements[2].WorksetId.IntegerValue,20)
    def test_stale_source(self):
        self.doc.elements[1].WorksetId=Id(20)
        with self.assertRaises(engine.MatchError): self.apply(3)
        self.assertEqual(self.doc.started,0)
    def test_closed_destination(self):
        self.doc.worksets[10].IsOpen=False
        with self.assertRaises(engine.MatchError): self.apply(2)
    def test_invalid_document(self):
        self.doc.IsWorkshared=False
        with self.assertRaises(engine.MatchError): self.apply(2)
    def test_entrypoint_selection_and_cancel_static(self):
        src=(BUNDLE/'script.py').read_text(encoding='utf-8')
        self.assertLess(src.index('GetElementIds()'),src.index('source_id = pick'))
        self.assertIn('except OperationCanceledException:',src)
        self.assertIn('while True:',src)
        self.assertIn('ObjectType.Element',src)
    def test_only_workset_mutation(self):
        text=(BUNDLE/'revo_match_workset_engine.py').read_text(encoding='utf-8')
        self.assertEqual(text.count('parameter.Set('),1)
        for banned in ('SetActiveWorksetId(', 'CheckoutWorksets(', 'CheckoutElements(', 'SynchronizeWithCentral(', 'SetGraphicOverrides(', '.Delete('):
            self.assertNotIn(banned,text)
    def test_protected_display_worksets(self):
        expected = {'Revo.tab/Workset.panel/DisplayWorksets.pushbutton/bundle.yaml': 'cf985a481df1866d95e57f0637b2b9e161b7ce8e93c9913702b35c981e5a3510', 'Revo.tab/Workset.panel/DisplayWorksets.pushbutton/script.py': 'e47f5d0c074a811a6a0b1b6847ae34ea2fb60de91d48aaee35f54cee2602fee5', 'Revo.tab/Workset.panel/DisplayWorksets.pushbutton/ui.xaml': 'f60001a90902be0f2ebb686c4039bb0d969cd78d1edc1c1d3cf6687f2ce0d97b'}
        for name, digest in expected.items():
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(), digest)
    def test_bundle_and_syntax(self):
        for name in ('script.py','revo_match_workset_engine.py'):
            ast.parse((BUNDLE/name).read_text(encoding='utf-8'))
        for icon in ('icon.png','icon.dark.png'):
            self.assertEqual((BUNDLE/icon).read_bytes()[16:24],b'\x00\x00\x00`\x00\x00\x00`')
        self.assertIn('Match\\nWorkset',(BUNDLE/'bundle.yaml').read_text(encoding='utf-8'))

class Canceled(Exception): pass

class TestSelectionFlow(unittest.TestCase):
    def setUp(self):
        self.doc = Doc()
        self.doc.worksets[10].Name = 'IE_Electrico'
        DB.ViewType = types.SimpleNamespace(**{k:k for k in (
            'FloorPlan','CeilingPlan','Elevation','ThreeD','Section','Detail','AreaPlan','EngineeringPlan')})
        self.view = types.SimpleNamespace(Id=Id(100), IsTemplate=False, ViewType='ThreeD')
        self.calls, self.alerts, self.picks, self.rectangles = [], [], [], []
        self.multi_batches = []
        self.preselected = []
        self.config = types.SimpleNamespace(config_mode=False)
        selection = types.ModuleType('Autodesk.Revit.UI.Selection')
        selection.ISelectionFilter = type('ISelectionFilter', (), {})
        selection.ObjectType = types.SimpleNamespace(Element='element')
        exceptions = types.ModuleType('Autodesk.Revit.Exceptions')
        exceptions.OperationCanceledException = Canceled
        fake = types.ModuleType('pyrevit')
        fake.EXEC_PARAMS = self.config
        fake.forms = types.SimpleNamespace(alert=lambda msg, **kw: self.alerts.append(msg))
        fake.script = types.SimpleNamespace(get_logger=lambda:types.SimpleNamespace(warning=lambda msg:None,error=lambda msg:None))
        self.sel = types.SimpleNamespace(GetElementIds=lambda:list(self.preselected), PickObject=self.pick, PickObjects=self.multi, PickElementsByRectangle=self.rectangle)
        fake.revit = types.SimpleNamespace(uidoc=types.SimpleNamespace(Document=self.doc,ActiveView=self.view,Selection=self.sel))
        sys.modules.update({'Autodesk.Revit.UI':types.ModuleType('Autodesk.Revit.UI'), 'Autodesk.Revit.UI.Selection':selection, 'Autodesk.Revit.Exceptions':exceptions, 'pyrevit':fake, 'revo_match_workset_engine':engine})
        flow_spec = importlib.util.spec_from_file_location('flow_test', BUNDLE/'script.py')
        self.flow = importlib.util.module_from_spec(flow_spec); flow_spec.loader.exec_module(self.flow)
    def pick(self, object_type, filt, prompt):
        self.calls.append(('pick',prompt))
        if not self.picks: raise Canceled()
        return types.SimpleNamespace(ElementId=Id(self.picks.pop(0)))
    def multi(self, object_type, filt, prompt):
        self.calls.append(('multi',prompt))
        # Native selection session has not yet returned: no writes allowed.
        self.assertEqual(self.doc.started,0)
        if not self.multi_batches: raise Canceled()
        batch = self.multi_batches.pop(0)
        if callable(batch): batch = batch()
        return [types.SimpleNamespace(ElementId=Id(k)) for k in batch]
    def rectangle(self, filt, prompt):
        self.calls.append(('rectangle',prompt))
        if not self.rectangles: raise Canceled()
        return [self.doc.elements[k] for k in self.rectangles.pop(0)]
    def test_one_preselected_is_target(self):
        self.preselected=[Id(2)]; self.picks=[1]; self.flow.main()
        self.assertEqual(self.doc.elements[2].WorksetId.IntegerValue,10)
        self.assertEqual(self.doc.elements[1].writes,0)
        self.assertIn('1 preselected target(s) will receive',self.calls[0][1]); self.assertEqual(self.alerts,[])
    def test_multiple_preselected_both_modes(self):
        for mode in (False,True):
            self.config.config_mode=mode; self.preselected=[Id(2),Id(3)]; self.picks=[1]; self.flow.main()
        self.assertEqual(self.doc.commits,1); self.assertEqual(self.doc.elements[3].WorksetId.IntegerValue,10)
        self.assertTrue(all(c[0]=='pick' for c in self.calls)); self.assertEqual(self.alerts,[])
    def test_multi_finish_one_batch(self):
        self.picks=[1]; self.multi_batches=[[2,3,1,2,4]]; self.flow.main()
        self.assertEqual(self.doc.commits,1); self.assertIn('SOURCE',self.calls[0][1]); self.assertIn('IE_Electrico',self.calls[1][1]); self.assertIn('Finish',self.calls[1][1]); self.assertEqual(self.alerts,[])
        self.assertEqual([c[0] for c in self.calls],['pick','multi'])
        self.assertEqual([e.writes for e in self.doc.elements.values()],[0,1,1,0])
    def test_multi_cancel_after_source(self):
        self.picks=[1]; self.flow.main()
        self.assertEqual(self.doc.started,0); self.assertEqual(self.alerts,[])
        self.assertEqual([c[0] for c in self.calls],['pick','multi'])
    def test_multi_empty_no_writes(self):
        self.picks=[1]; self.multi_batches=[[]]; self.flow.main()
        self.assertEqual(self.doc.started,0); self.assertEqual(self.alerts,[])
    def test_multi_single_target(self):
        self.picks=[1]; self.multi_batches=[[2]]; self.flow.main()
        self.assertEqual(self.doc.commits,1); self.assertEqual(self.doc.elements[2].WorksetId.IntegerValue,10)
    def test_multi_skips_restricted(self):
        self.doc.elements[2].Pinned=True
        self.picks=[1]; self.multi_batches=[[2,3]]; self.flow.main()
        self.assertEqual(self.doc.commits,1); self.assertEqual(self.doc.elements[2].writes,0)
        self.assertEqual(self.doc.elements[3].WorksetId.IntegerValue,10); self.assertEqual(len(self.alerts),1)
    def test_multi_failure_rolls_back(self):
        self.doc.elements[3].fail=True
        self.picks=[1]; self.multi_batches=[[2,3]]; self.flow.main()
        self.assertEqual(self.doc.rollbacks,1); self.assertEqual(self.doc.commits,0)
        self.assertEqual(self.doc.elements[2].WorksetId.IntegerValue,20); self.assertEqual(len(self.alerts),1)
    def test_multi_context_change_blocks_batch(self):
        def change_view():
            self.view.Id=Id(101)
            return [2,3]
        self.picks=[1]; self.multi_batches=[change_view]; self.flow.main()
        self.assertEqual(self.doc.started,0); self.assertEqual(len(self.alerts),1)
    def test_multi_source_changed_blocks_batch(self):
        def change_source():
            self.doc.elements[1].WorksetId=Id(20)
            return [2,3]
        self.picks=[1]; self.multi_batches=[change_source]; self.flow.main()
        self.assertEqual(self.doc.started,0); self.assertEqual(len(self.alerts),1)
    def test_rectangle_batches_empty_and_source(self):
        self.config.config_mode=True; self.picks=[1]; self.rectangles=[[],[1,2],[3]]; self.flow.main()
        self.assertEqual(self.doc.commits,2); self.assertEqual(self.doc.elements[1].writes,0)
        self.assertEqual([c[0] for c in self.calls],['pick','rectangle','rectangle','rectangle','rectangle']); self.assertEqual(self.alerts,[])
    def test_cancel_source_no_changes(self):
        self.preselected=[Id(2)]; self.flow.main(); self.assertEqual(self.doc.started,0); self.assertEqual(self.alerts,[])
    def test_cancel_before_first_rectangle(self):
        self.config.config_mode=True; self.picks=[1]; self.flow.main(); self.assertEqual(self.doc.started,0); self.assertEqual(self.alerts,[])
    def test_rectangle_failure_rolls_back(self):
        self.config.config_mode=True; self.picks=[1]; self.rectangles=[[2,3]]; self.doc.elements[3].fail=True; self.flow.main()
        self.assertEqual(self.doc.rollbacks,1); self.assertEqual(self.doc.elements[2].WorksetId.IntegerValue,20); self.assertEqual(len(self.alerts),1)
    def test_legacy_shiftclick_fallback(self):
        del sys.modules['pyrevit'].EXEC_PARAMS; self.flow.__shiftclick__=True
        self.assertTrue(self.flow.rectangle_mode_requested())

if __name__=='__main__': unittest.main(verbosity=2)
