# Changelog

All notable changes to **Revo.extension** will be documented in this file.
This project follows [Semantic Versioning](https://semver.org/).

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