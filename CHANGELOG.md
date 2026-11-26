# Changelog

All notable changes to **Revo.extension** will be documented in this file.
This project follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

No pending changes in the prepared checkpoint.

## [0.1.1] - 2026-11-26

### Full experimental checkpoint

- Owner explicitly selected the previously validated Multiple behavior and authorized v0.1.1. Restored the exact runtime files from the Multiple patch; rejected the later Continuous normal-click experiment. Normal Finish completes the command, not another selection cycle. Shift-click rectangle loop remains unchanged.
- Synchronized documentation and added a release integrity guard; retained the original 31 regression checks. No official RevoManager changes or migration. Runtime compatibility certification remains pending; commit and push are performed locally by the owner.

### Consolidated experimental changes

- Added Match Workset direct pick and preselection modes, isolated transaction engine and dual icons.
- Refined source/target prompts and added native rectangle selection via Shift-click; one or many preselected elements always remain targets. Mutation engine and existing ribbon identity unchanged.
- Normal click now uses native PickObjects after SOURCE, with Finish/Cancel and one eligible batch / Undo; previous Shift-click rectangle and preselection remain intact. TAB and rectangle inside normal multi-pick require real Revit validation.
- Expanded target range to Revit 2021-2027; real host validation remains pending.
- Added laboratory PROMT, MASTER/AI_CONTEXT, official rule reference and regression checklist.
- Existing Display Worksets source, UI and metadata preserved.

## [0.1.0] - 2026-11-24

### Added
- Initial private release of **Revo.extension** for Revit 2025 + pyRevit.
- Ribbon tab **Revo** with **Workset** panel.
- **Display Worksets** tool (`DisplayWorksets.pushbutton`):
  - Native control of Revit `WorksharingDisplaySettings` and `WorksharingDisplayMode` (`Worksets` / `Off`).
  - Automatic detection of active worksets and element counts in the current graphical view.
  - Custom borderless WPF UI aligned with the RevoManager visual design system.
  - Automatic **Dark / Light** theme detection via `UIThemeManager.CurrentTheme`.
  - Real-time search box, filter tabs (`All`, `In View`, `Selected`), bulk selection actions, and scroll-preserving updates.
  - Strictly unique high-contrast **Auto colors** generator (zero RGB duplicates guaranteed across all worksets).
  - Stable command identifier via `bundle.yaml` for Revit Keyboard Shortcuts (`KS`).