# Revo.extension

> **Private Repository — Internal BIM/MEP Engineering Tooling**  
> Do not publish, share, or redistribute this codebase, its assets, or documentation outside authorized personnel.

**Version:** `v0.1.0`  
**Target Platform:** Autodesk Revit 2025 (.NET 8.0)  
**Framework:** pyRevit (v6.5.5+ / v7.x — IronPython 2.7.12 default engine)  
**UI System:** Native WPF aligned with **RevoManager** (automatic Revit Dark & Light theme support)

---

## Overview

`Revo.extension` is a custom **pyRevit** toolbar engineered for **Autodesk Revit 2025**. It streamlines repetitive BIM/MEP coordination workflows through clean, fast, and defensively coded tools designed to match the visual standards of the companion **RevoManager** plugin ecosystem.

All tools follow strict reliability standards: native Revit API compliance for .NET 8, non-destructive workflows, automatic Revit UI theme detection, and stable command registration for Keyboard Shortcuts (`KS`).

---

## Requirements

| Component | Requirement | Notes |
|---|---|---|
| **Autodesk Revit** | Revit 2025 (.NET 8) | Earlier .NET Framework 4.8 setups are not targeted |
| **pyRevit** | v6.5.5+ / v7.x (Revit 2025 build) | Uses the default **IronPython 2.7.12** engine |
| **Git** | Git for Windows | Required for cloning and pulling updates from the private repo |
| **Local Folder** | Non-synced local path | Recommended: `C:\MisPluginsRevit\` (avoid OneDrive/SharePoint folders to prevent sync locks) |

---

## Repository Structure

```text
Revo.extension/
├── .gitignore                             # Excludes caches, temp files, IDE settings, and Revit backups
├── README.md                              # Project documentation and installation guide
├── CHANGELOG.md                           # Semantic version history
├── AI_CONTEXT.md                          # Complete architecture & Golden Rules for AI handoff
├── lib/                                   # Shared modules/theme utilities (created as tools expand)
└── Revo.tab/
    └── Workset.panel/
        └── DisplayWorksets.pushbutton/
            ├── bundle.yaml                # Ribbon title, tooltip, and author metadata
            ├── ui.xaml                    # Borderless WPF interface (DynamicResource Dark/Light)
            └── script.py                  # IronPython 2.7 logic, theme loader, and API guards
```

---

## Installation

### 1. Clone the Private Repository
Open PowerShell or VS Code Terminal and clone the repository into a short, local path outside OneDrive:

```powershell
mkdir C:\MisPluginsRevit
cd C:\MisPluginsRevit
git clone https://github.com/<YOUR_USERNAME>/Revo.extension.git
```

### 2. Register the Extension in pyRevit
1. Open **Autodesk Revit 2025**.
2. Go to the **pyRevit** tab and click **Settings**.
3. Under **Custom Extension Directories**, click **Add Folder**.
4. Select the **parent folder** (`C:\MisPluginsRevit`) — *do not select `Revo.extension` directly*.
5. Click **Save Settings and Reload**.

### 3. Restart Revit (Required for Keyboard Shortcuts)
Perform a **full close and restart of Revit 2025** after initial installation (or whenever a new `.pushbutton` is added or renamed) so Revit indexes the commands in **Keyboard Shortcuts (`KS`)**.

---

## Updating to Newer Versions

To pull the latest changes from the private repository:

```powershell
cd C:\MisPluginsRevit\Revo.extension
git pull origin main
```

- **Script / XAML updates (`script.py`, `ui.xaml`):** Effective immediately on the next button click (no reload required).
- **Metadata / Icon updates (`bundle.yaml`, `icon.png`, `icon.dark.png`):** Click **pyRevit → Reload**.
- **New or renamed buttons (`.pushbutton`):** Perform a **full Revit restart** to update Keyboard Shortcuts.

---

## Tools Included

### Workset Panel

#### Display Worksets
- **Ribbon Path:** `Revo > Workset > Display Worksets`
- **Command Folder:** `DisplayWorksets.pushbutton`
- **Purpose:** Manages Revit's native **Worksharing Display Settings** per user workset and toggles **Worksharing Display Mode** (`Worksets` / `Off`) in the active graphical view without applying per-element graphic overrides.

**Key Features:**
- **Active View Detection:** Automatically scans the active view (`FloorPlan`, `CeilingPlan`, `Elevation`, `ThreeD`, `Section`, `Detail`, `AreaPlan`, `EngineeringPlan`), counts visible elements per user workset, and sorts active worksets to the top.
- **Native Worksharing Control:** Reads and writes directly to `WorksharingDisplaySettings` and toggles `WorksharingDisplayMode.Worksets` / `WorksharingDisplayMode.Off`. Unchecked worksets remain uncolored.
- **Zero-Duplicate Auto Colors:** Generates strictly unique, perceptually separated high-contrast RGB colors across all worksets (reserving unselected worksets' colors to guarantee zero collisions). Clicking **Auto colors** repeatedly cycles fresh unique palettes.
- **Custom Color Picker:** Click any color swatch to assign a custom RGB color (auto-selects the workset on confirmation).
- **Fast Filtering & Bulk Selection:**
  - Tabs: `All (N)`, `In View (N)`, `Selected (N)`.
  - Real-time search box with clear button (`✕`) and `Esc` shortcut.
  - Actions: `Select visible`, `Clear visible`, `Select active in view`, and master header checkbox.
  - Scroll position is preserved when toggling checkboxes or changing colors.
- **Automatic Dark / Light Theme:** Detects Revit's active UI theme via `UIThemeManager.CurrentTheme` and dynamically renders the matching RevoManager Dark or Light palette.

---

## Keyboard Shortcuts (`KS`)

1. Restart Revit 2025 completely after installing or adding buttons.
2. Press **`KS`** in Revit to open **Keyboard Shortcuts**.
3. Search for **`Display Worksets`** under path **`Revo>Workset`**.
4. Assign your preferred key combination and click **OK**.

---

## Development & AI Handoff

This repository includes a master engineering specification in [`AI_CONTEXT.md`](./AI_CONTEXT.md).  
Before developing new tools or modifying existing ones, review:

- **[`AI_CONTEXT.md`](./AI_CONTEXT.md):** Full technical architecture, official Dark/Light RGB theme tokens, IronPython 2.7.12 & Revit 2025 (.NET 8) rules, CLR assembly requirements, and UI anatomy.
- **[`CHANGELOG.md`](./CHANGELOG.md):** Detailed release history following Semantic Versioning (`vMAJOR.MINOR.PATCH`).

### Summary of Core Engineering Standards
- **100% English** UI, labels, code, comments, and documentation.
- **IronPython 2.7.12** syntax compliance (no Python 3-only syntax).
- **Revit 2025 API** compliance (`ElementId.Value` 64-bit, `UnitTypeId`, safe transactions).
- **Explicit CLR references** (`System`, `System.Drawing`, `System.Windows.Forms`, `WindowsBase`, `PresentationCore`, `PresentationFramework`).
- **No spaces** in `.pushbutton` folder names + mandatory `bundle.yaml` for Keyboard Shortcut stability.
- **Dual icons** (`icon.png` + `icon.dark.png` at `96×96 px`) when adding custom button graphics.

---

## Troubleshooting

| Issue | Cause | Solution |
|---|---|---|
| Tab `Revo` does not appear | Wrong path added in pyRevit Settings | Register `C:\MisPluginsRevit` (parent folder), not `Revo.extension` directly |
| Command missing in Keyboard Shortcuts (`KS`) | Only pyRevit *Reload* was used | Close and restart Revit 2025 completely |
| File read / lock errors in Revit | Extension stored inside OneDrive | Move the repo to a local non-synced path (e.g., `C:\MisPluginsRevit`) |
| Alert: *"This project is not workshared"* | Model does not have Worksharing enabled | Open a workshared project (`.rvt`) before running **Display Worksets** |
| Alert: *"Switch to a graphical model view"* | Active view is a Schedule, Sheet, or Template | Switch to a 3D view, Floor Plan, Section, Elevation, or Detail view |

---

## Confidentiality & License

**All Rights Reserved — Private & Confidential.**  
This software is proprietary internal tooling. Unauthorized copying, public hosting, distribution, or external disclosure is strictly prohibited.