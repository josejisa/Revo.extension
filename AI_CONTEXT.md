# Revo.extension — MASTER / AI continuity

Current baseline prepared for commit: v0.1.1, Full experimental closure expressly authorized by the owner. The exact Match Workset Multiple behavior was positively reported by the owner and selected for restoration; the Continuous experiment was rejected. The previously supplied ZIP and exact Multiple patch are the source of this package; the current local tree and Git commit are not independently available. Host/version certification remains pending. Visual Studio 2026; private Git repository, independent of RevoManager V1.0.23. See PROMT.md and its official reference before any intervention.

## Architecture and protected scope

- `Revo.tab/Workset.panel/DisplayWorksets.pushbutton`: existing script, XAML and bundle unchanged byte-for-byte in this incremental. Existing native worksharing display, auto colors, theme palettes, controls and shortcuts are protected. Do not infer the official RevoManager Legend exists here.
- `MatchWorkset.pushbutton`: stable bundle name, English metadata, dual 96px icons, `script.py` selection orchestration, `revo_match_workset_engine.py` isolated native write engine. No new window, profiles, lists, automatic matching or settings. No linkage to Display Worksets; native Revit colors should reflect workset changes, pending runtime verification. No RevoManager dependency.

## Match Workset functional contract

- No preselection, normal click: pick correct SOURCE, then native `PickObjects(ObjectType.Element, ISelectionFilter, String)` collects TARGET references. Keep Multiple checked, Finish completes and applies one eligible batch/Undo; Esc/Cancel before completion makes no changes. Revit may return after a single target if Multiple is unchecked. No write during picking. TAB and rectangle gestures inside PickObjects are not certified; use Shift-click for explicit rectangle selection.
- No preselection, Shift-click: same source pick, then native `PickElementsByRectangle(ISelectionFilter, String)` repeatedly; each nonempty rectangle is one eligible batch/Undo. Esc finishes. No keyboard hook or extra window. Mode is chosen at invocation, not during a pick.
- Explicit native status prompts identify SOURCE and TARGET and, after source pick, the destination workset name; no mode inversion for a single preselected element. Tooltip explains both invocation modes.
- With preselection (one or more, normal or Shift-click): freeze original IDs before reference pick; pick correct reference; evaluate all original targets. Eligible changes are one atomic transaction, no-ops excluded; invalid targets are reported and not written. A transaction/write failure rolls back the eligible batch when rollback is confirmed; no retry. Never overwrite the reference. No success dialog.
- Local, valid, workshared project, graphical view; verify document/view and reference workset again. Only open user worksets. Exclude linked instances/documents, types, view-specific elements, groups and assemblies (including members); pinned targets, read-only/non-integer workset parameter and known other-owner targets blocked. Revit may still reject due to permissions or model constraints; native failure processing remains authoritative. No explicit checkout, sync, active workset change, geometric edit, display overrides or selection rewrite. Source may be pinned or owned by another user because only read. If reference and target already share workset, no write.
- `ELEM_PARTITION_PARAM.Set(Int32(WorksetId.IntegerValue))` is the only mutation. Verify actual workset after regeneration and commit. `ElementId.Value` with `IntegerValue` fallback is for identity only. No transaction is left intentionally open; pending native processing is reported and no further writes attempted. Actual native cascades/constraints must be tested, not assumed impossible.

## Compatibility and verification

Target 2021–2027, using a compatible pyRevit distribution/engine for each host, IronPython 2.7 baseline. Revit 2021–2024 use .NET Framework, 2025–2026 .NET 8, 2027 requires its supported runtime/pyRevit build. Existing Display Worksets uses API present by 2021; actual runtime/theme behavior remains to be verified. No separate DLLs, no forced CLR upgrade. API references: Autodesk Elements in Worksets developer guide (2024), WorksetId.IntegerValue (2026); pyRevit architecture and release qualification docs. See `Pruebas/Regression/test_match_workset.py` for local mock checks and `Pruebas/VALIDATION.md` for actual host checklist. Do not mark any version certified until user provides evidence.

## Selection refinement evidence

Owner video (46 seconds) demonstrates ambiguity and lack of rectangular target picking. The previous incremental added native rectangular selection as a pyRevit alternate click mode. The selected Multiple checkpoint preserves it and replaces normal repeated single target picks with native multi-pick and one batch on completion. Normal Finish terminates the command; the later repeated normal multi-pick loop was rejected and is not retained. The mutation engine remains byte-for-byte identical. See Autodesk Selection API and pyRevit Click modes documentation. Actual status-bar visibility, Shift-click, rectangle direction semantics, Undo and host behavior remain to be tested; no official project changes.


## v0.1.1 Full closure

All eight runtime bundle files (three Display Worksets, five Match Workset) are restored byte-for-byte from the Multiple patch. All previous offline regression checks are retained; the release guard pins those files, the official rule snapshot and the original regression suite. The version is maintained in repository documentation; no new version mechanism or changes to the runtime bundles are introduced. No BAT, user manual, RevoManager patch or migration is authorized. Verify the overlay against local Git changes before commit.
