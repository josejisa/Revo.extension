# -*- coding: utf-8 -*-
__title__ = "Display\nWorksets"
__doc__ = "Configure native Worksharing Display Settings for worksets and toggle Worksets display mode in the active view."

import clr
clr.AddReference("System")
clr.AddReference("System.Drawing")
clr.AddReference("System.Windows.Forms")
clr.AddReference("WindowsBase")
clr.AddReference("PresentationCore")
clr.AddReference("PresentationFramework")

from System import Byte
from System.Drawing import Color as WinColor
from System.Windows import CornerRadius, SystemParameters, Visibility
from System.Windows.Forms import ColorDialog, DialogResult
from System.Windows.Media import SolidColorBrush, Color as MediaColor

from Autodesk.Revit.DB import (
    Color as RevitColor,
    FilteredElementCollector,
    FilteredWorksetCollector,
    ViewType,
    WorksetId,
    WorksetKind,
    WorksharingDisplayGraphicSettings,
    WorksharingDisplayMode,
    WorksharingDisplaySettings,
)
from Autodesk.Revit.UI import UITheme, UIThemeManager
from pyrevit import forms, revit, script


SUPPORTED_VIEW_TYPES = [
    ViewType.FloorPlan,
    ViewType.CeilingPlan,
    ViewType.Elevation,
    ViewType.ThreeD,
    ViewType.Section,
    ViewType.Detail,
    ViewType.AreaPlan,
    ViewType.EngineeringPlan,
]

CURATED_BASE_COLORS = [
    (46, 134, 222),   # Vivid Blue
    (231, 76, 60),    # Crimson Red
    (46, 204, 113),   # Emerald Green
    (243, 156, 18),   # Amber Orange
    (155, 89, 182),   # Amethyst Purple
    (0, 188, 212),    # Cyan
    (233, 30, 99),    # Magenta Pink
    (139, 195, 74),   # Lime Green
    (255, 87, 34),    # Deep Orange
    (63, 81, 181),    # Indigo
    (0, 150, 136),    # Teal
    (255, 193, 7),    # Gold Yellow
]

DARK_THEME = {
    "BgWindow": (40, 51, 63),
    "BgHeader": (36, 46, 57),
    "BgBanner": (44, 56, 70),
    "BgCard": (49, 61, 75),
    "BgControl": (42, 53, 66),
    "BgControlHover": (56, 70, 87),
    "BgGridHeader": (58, 70, 84),
    "BgRow": (49, 61, 75),
    "BgRowHover": (59, 73, 89),
    "BorderWindow": (77, 93, 112),
    "BorderSubtle": (70, 84, 101),
    "BorderControl": (83, 98, 117),
    "TextPrimary": (237, 242, 247),
    "TextSecondary": (160, 174, 192),
    "TextMuted": (123, 138, 155),
    "AccentBg": (47, 116, 208),
    "AccentHover": (59, 130, 224),
    "AccentPressed": (35, 90, 166),
    "AccentSoftBg": (45, 72, 102),
    "AccentSoftBorder": (72, 120, 176),
    "AccentSoftText": (138, 184, 248),
    "DangerBg": (63, 43, 49),
    "DangerHover": (83, 53, 62),
    "DangerBorder": (125, 70, 78),
    "DangerText": (245, 155, 155),
    "ScrollTrack": (39, 50, 62),
    "ScrollThumb": (83, 99, 117),
    "ScrollThumbHover": (107, 126, 148),
    "BadgeActiveBg": (33, 71, 58),
    "BadgeActiveFg": (110, 231, 183),
    "BadgeInactiveBg": (59, 71, 86),
    "BadgeInactiveFg": (148, 163, 184),
}

LIGHT_THEME = {
    "BgWindow": (243, 245, 248),
    "BgHeader": (255, 255, 255),
    "BgBanner": (238, 242, 247),
    "BgCard": (255, 255, 255),
    "BgControl": (255, 255, 255),
    "BgControlHover": (241, 245, 249),
    "BgGridHeader": (230, 232, 236),
    "BgRow": (255, 255, 255),
    "BgRowHover": (239, 246, 255),
    "BorderWindow": (195, 206, 220),
    "BorderSubtle": (216, 223, 232),
    "BorderControl": (203, 212, 224),
    "TextPrimary": (30, 41, 59),
    "TextSecondary": (71, 85, 105),
    "TextMuted": (100, 116, 139),
    "AccentBg": (37, 115, 232),
    "AccentHover": (29, 100, 208),
    "AccentPressed": (23, 82, 173),
    "AccentSoftBg": (230, 240, 253),
    "AccentSoftBorder": (147, 197, 253),
    "AccentSoftText": (29, 95, 204),
    "DangerBg": (254, 242, 242),
    "DangerHover": (254, 226, 226),
    "DangerBorder": (252, 165, 165),
    "DangerText": (220, 38, 38),
    "ScrollTrack": (241, 245, 249),
    "ScrollThumb": (203, 213, 225),
    "ScrollThumbHover": (148, 163, 184),
    "BadgeActiveBg": (220, 252, 231),
    "BadgeActiveFg": (21, 128, 61),
    "BadgeInactiveBg": (241, 245, 249),
    "BadgeInactiveFg": (100, 116, 139),
}


def clamp_byte(val):
    return Byte(max(0, min(255, int(val))))


def make_brush(r, g, b):
    brush = SolidColorBrush(MediaColor.FromRgb(clamp_byte(r), clamp_byte(g), clamp_byte(b)))
    brush.Freeze()
    return brush


def is_revit_dark_theme():
    try:
        return UIThemeManager.CurrentTheme == UITheme.Dark
    except Exception:
        return True


def hsv_to_rgb(h, s, v):
    h = float(h) % 1.0
    i = int(h * 6.0)
    f = (h * 6.0) - i
    p = v * (1.0 - s)
    q = v * (1.0 - f * s)
    t = v * (1.0 - (1.0 - f) * s)
    i = i % 6
    if i == 0:
        r, g, b = v, t, p
    elif i == 1:
        r, g, b = q, v, p
    elif i == 2:
        r, g, b = p, v, t
    elif i == 3:
        r, g, b = p, q, v
    elif i == 4:
        r, g, b = t, p, v
    else:
        r, g, b = v, p, q
    return (
        max(0, min(255, int(round(r * 255)))),
        max(0, min(255, int(round(g * 255)))),
        max(0, min(255, int(round(b * 255)))),
    )


def color_distance_sq(c1, c2):
    # Weighted RGB (redmean) perceptual distance squared
    rmean = (c1[0] + c2[0]) * 0.5
    dr = c1[0] - c2[0]
    dg = c1[1] - c2[1]
    db = c1[2] - c2[2]
    return (
        (2.0 + rmean / 256.0) * dr * dr
        + 4.0 * dg * dg
        + (2.0 + (255.0 - rmean) / 256.0) * db * db
    )


def build_candidate_pool(min_size, seed_index=0):
    candidates = []
    seen = set()

    if CURATED_BASE_COLORS:
        shift = seed_index % len(CURATED_BASE_COLORS)
        ordered_base = CURATED_BASE_COLORS[shift:] + CURATED_BASE_COLORS[:shift]
        for rgb in ordered_base:
            if rgb not in seen:
                seen.add(rgb)
                candidates.append(rgb)

    sat_levels = (0.86, 0.68, 0.52, 0.96)
    val_levels = (0.90, 0.76, 0.62, 0.98)
    hue_offset = (seed_index * 0.137) % 1.0
    golden_ratio = 0.618033988749895

    idx = 0
    max_attempts = max(min_size * 3, 600)
    while len(candidates) < min_size and idx < max_attempts:
        hue = (hue_offset + idx * golden_ratio) % 1.0
        sat = sat_levels[idx % len(sat_levels)]
        val = val_levels[(idx // len(sat_levels)) % len(val_levels)]
        rgb = hsv_to_rgb(hue, sat, val)
        if rgb not in seen:
            seen.add(rgb)
            candidates.append(rgb)
        idx += 1

    return candidates


def generate_unique_colors(count, reserved_rgbs=None, seed_index=0):
    """Return `count` strictly unique, perceptually separated RGB tuples."""
    if count <= 0:
        return []

    used = set()
    if reserved_rgbs:
        for rgb in reserved_rgbs:
            used.add((int(rgb[0]), int(rgb[1]), int(rgb[2])))

    pool_size = min(max(count * 4, 360), 1400)
    raw_pool = build_candidate_pool(pool_size + len(used), seed_index=seed_index)
    pool = [rgb for rgb in raw_pool if rgb not in used]

    chosen = []

    if pool:
        if used:
            min_dists = [
                min(color_distance_sq(c, u) for u in used) for c in pool
            ]
        else:
            first = pool.pop(0)
            chosen.append(first)
            used.add(first)
            min_dists = [color_distance_sq(c, first) for c in pool]

        while len(chosen) < count and pool:
            best_idx = 0
            best_dist = min_dists[0]
            for i in range(1, len(min_dists)):
                if min_dists[i] > best_dist:
                    best_dist = min_dists[i]
                    best_idx = i

            picked = pool.pop(best_idx)
            min_dists.pop(best_idx)

            if picked in used:
                continue

            chosen.append(picked)
            used.add(picked)

            for i in range(len(pool)):
                d = color_distance_sq(pool[i], picked)
                if d < min_dists[i]:
                    min_dists[i] = d

    # Bulletproof coprime fallback (181 * 183 * 185 = 6,127,755 unique RGBs)
    step = 0
    while len(chosen) < count:
        r = 40 + ((step * 67 + seed_index * 19) % 181)
        g = 40 + ((step * 113 + seed_index * 31) % 183)
        b = 40 + ((step * 157 + seed_index * 47) % 185)
        rgb = (r, g, b)
        if rgb not in used:
            chosen.append(rgb)
            used.add(rgb)
        step += 1

    return chosen


class WorksetItem(object):
    def __init__(self, workset_id, name, count_in_view, rgb, is_selected, theme):
        self.workset_id = workset_id
        self.Name = name
        self.count_in_view = count_in_view
        self.IsActiveInView = count_in_view > 0
        self.r, self.g, self.b = int(rgb[0]), int(rgb[1]), int(rgb[2])
        self.IsSelected = bool(is_selected)

        if self.IsActiveInView:
            self.BadgeText = "In View ({})".format(count_in_view)
            self.BadgeBg = make_brush(*theme["BadgeActiveBg"])
            self.BadgeFg = make_brush(*theme["BadgeActiveFg"])
        else:
            self.BadgeText = "Not in View"
            self.BadgeBg = make_brush(*theme["BadgeInactiveBg"])
            self.BadgeFg = make_brush(*theme["BadgeInactiveFg"])

    @property
    def ColorBrush(self):
        return make_brush(self.r, self.g, self.b)

    @property
    def HexCode(self):
        return "#{:02X}{:02X}{:02X}".format(self.r, self.g, self.b)

    @property
    def SwatchOpacity(self):
        return 1.0 if self.IsSelected else 0.28

    def get_revit_color(self):
        return RevitColor(clamp_byte(self.r), clamp_byte(self.g), clamp_byte(self.b))


class DisplayWorksetsWindow(forms.WPFWindow):
    def __init__(self, xaml_file, view_name, is_mode_on, items, is_dark):
        forms.WPFWindow.__init__(self, xaml_file)
        self.is_dark = is_dark
        self.theme = DARK_THEME if is_dark else LIGHT_THEME
        self.all_items = items
        self.filtered_items = list(items)
        self.filter_mode = "all"
        self.result_action = None
        self._is_maximized = False
        self._normal_bounds = None
        self._palette_seed = 0

        self.apply_theme()

        active_count = sum(1 for i in items if i.IsActiveInView)
        self.view_name_text.Text = view_name
        self.view_stats_text.Text = "({} active of {} worksets)".format(
            active_count, len(items)
        )
        self.theme_label_text.Text = "  •  Theme: {}".format(
            "Dark" if is_dark else "Light"
        )

        if is_mode_on:
            self.mode_badge_text.Text = "Worksets Display: ON"
            self.mode_badge.Background = make_brush(*self.theme["BadgeActiveBg"])
            self.mode_badge_text.Foreground = make_brush(*self.theme["BadgeActiveFg"])
            self.mode_dot.Fill = make_brush(*self.theme["BadgeActiveFg"])
        else:
            self.mode_badge_text.Text = "Worksets Display: OFF"
            self.mode_badge.Background = make_brush(*self.theme["BadgeInactiveBg"])
            self.mode_badge_text.Foreground = make_brush(*self.theme["BadgeInactiveFg"])
            self.mode_dot.Fill = make_brush(*self.theme["BadgeInactiveFg"])

        self.tab_all.Content = "All ({})".format(len(items))
        self.tab_active.Content = "In View ({})".format(active_count)

        self.update_filter_tabs()
        self.refresh_list(preserve_scroll=False)

    def apply_theme(self):
        for key, rgb in self.theme.items():
            self.Resources[key] = make_brush(*rgb)

    def titlebar_mouse_down(self, sender, args):
        try:
            if args.ClickCount == 2:
                self.toggle_maximize()
            else:
                if self._is_maximized:
                    self.toggle_maximize()
                self.DragMove()
        except Exception:
            pass

    def toggle_maximize(self):
        if not self._is_maximized:
            self._normal_bounds = (self.Left, self.Top, self.Width, self.Height)
            wa = SystemParameters.WorkArea
            self.Left = wa.Left
            self.Top = wa.Top
            self.Width = wa.Width
            self.Height = wa.Height
            self.root_border.CornerRadius = CornerRadius(0)
            self.btn_maximize.Content = "❐"
            self._is_maximized = True
        else:
            if self._normal_bounds:
                self.Left, self.Top, self.Width, self.Height = self._normal_bounds
            self.root_border.CornerRadius = CornerRadius(10)
            self.btn_maximize.Content = "☐"
            self._is_maximized = False

    def maximize_click(self, sender, args):
        self.toggle_maximize()

    def help_click(self, sender, args):
        forms.alert(
            "Display Worksets controls Revit's native Worksharing Display Settings.\n\n"
            "- Click any color swatch to pick a custom color.\n"
            "- Use 'Auto colors' to assign strictly unique, high-contrast colors.\n"
            "- Unchecked worksets stay uncolored when Worksets Display is ON.\n"
            "- Press Esc to clear search or close.\n"
            "- Keyboard Shortcuts: assign a shortcut in Revit KS under 'Revo > Workset'.",
            title="Revo - Display Worksets",
        )

    def window_key_down(self, sender, args):
        try:
            if str(args.Key) == "Escape":
                if self.search_box.Text:
                    self.search_box.Text = ""
                else:
                    self.result_action = None
                    self.Close()
        except Exception:
            pass

    def update_filter_tabs(self):
        active_bg = make_brush(*self.theme["BgCard"])
        inactive_bg = make_brush(*self.theme["BgBanner"])
        active_fg = make_brush(*self.theme["TextPrimary"])
        inactive_fg = make_brush(*self.theme["TextSecondary"])

        tabs = {
            "all": self.tab_all,
            "active": self.tab_active,
            "selected": self.tab_selected,
        }
        for key, btn in tabs.items():
            is_curr = key == self.filter_mode
            btn.Background = active_bg if is_curr else inactive_bg
            btn.Foreground = active_fg if is_curr else inactive_fg

    def refresh_list(self, preserve_scroll=True):
        scroll_pos = self.list_scroll.VerticalOffset if preserve_scroll else 0.0
        query = self.search_box.Text.strip().lower()

        result = []
        for item in self.all_items:
            if self.filter_mode == "active" and not item.IsActiveInView:
                continue
            if self.filter_mode == "selected" and not item.IsSelected:
                continue
            if query and query not in item.Name.lower():
                continue
            result.append(item)

        self.filtered_items = result
        self.workset_list.ItemsSource = None
        self.workset_list.ItemsSource = self.filtered_items
        self.update_status()

        if preserve_scroll and scroll_pos > 0:
            try:
                self.workset_list.UpdateLayout()
                self.list_scroll.ScrollToVerticalOffset(scroll_pos)
            except Exception:
                pass

    def update_status(self):
        total = len(self.all_items)
        visible = len(self.filtered_items)
        selected_total = sum(1 for i in self.all_items if i.IsSelected)
        selected_active = sum(
            1 for i in self.all_items if i.IsSelected and i.IsActiveInView
        )

        self.tab_selected.Content = "Selected ({})".format(selected_total)
        self.visible_count_text.Text = "{} visible / {} total".format(visible, total)
        self.footer_summary_text.Text = (
            "{} of {} worksets selected  •  {} active in current view selected."
        ).format(selected_total, total, selected_active)

        all_visible_checked = visible > 0 and all(
            i.IsSelected for i in self.filtered_items
        )
        self.chk_select_all_header.IsChecked = all_visible_checked

    def filter_all_click(self, sender, args):
        self.filter_mode = "all"
        self.update_filter_tabs()
        self.refresh_list(preserve_scroll=False)

    def filter_active_click(self, sender, args):
        self.filter_mode = "active"
        self.update_filter_tabs()
        self.refresh_list(preserve_scroll=False)

    def filter_selected_click(self, sender, args):
        self.filter_mode = "selected"
        self.update_filter_tabs()
        self.refresh_list(preserve_scroll=False)

    def search_text_changed(self, sender, args):
        has_text = bool(self.search_box.Text)
        self.search_placeholder.Visibility = (
            Visibility.Collapsed if has_text else Visibility.Visible
        )
        self.clear_search_btn.Visibility = (
            Visibility.Visible if has_text else Visibility.Collapsed
        )
        self.refresh_list(preserve_scroll=False)

    def clear_search_click(self, sender, args):
        self.search_box.Text = ""
        self.search_box.Focus()

    def header_checkbox_click(self, sender, args):
        target_state = bool(sender.IsChecked)
        for item in self.filtered_items:
            item.IsSelected = target_state
        self.refresh_list(preserve_scroll=True)

    def item_checkbox_click(self, sender, args):
        item = sender.Tag
        if item is not None:
            item.IsSelected = bool(sender.IsChecked)
            self.refresh_list(preserve_scroll=True)

    def color_button_click(self, sender, args):
        item = sender.Tag
        if item is None:
            return
        dialog = ColorDialog()
        try:
            dialog.FullOpen = True
            dialog.Color = WinColor.FromArgb(item.r, item.g, item.b)
            if dialog.ShowDialog() == DialogResult.OK:
                c = dialog.Color
                item.r, item.g, item.b = int(c.R), int(c.G), int(c.B)
                item.IsSelected = True
                self.refresh_list(preserve_scroll=True)
        finally:
            dialog.Dispose()

    def select_all_click(self, sender, args):
        for item in self.filtered_items:
            item.IsSelected = True
        self.refresh_list(preserve_scroll=True)

    def deselect_all_click(self, sender, args):
        for item in self.filtered_items:
            item.IsSelected = False
        self.refresh_list(preserve_scroll=True)

    def select_active_click(self, sender, args):
        for item in self.all_items:
            item.IsSelected = item.IsActiveInView
        self.refresh_list(preserve_scroll=True)

    def auto_colors_click(self, sender, args):
        selected_items = [i for i in self.all_items if i.IsSelected]
        targets = selected_items if selected_items else self.filtered_items
        if not targets:
            return

        target_set = set(targets)
        reserved = set(
            (i.r, i.g, i.b) for i in self.all_items if i not in target_set
        )

        new_colors = generate_unique_colors(
            len(targets),
            reserved_rgbs=reserved,
            seed_index=self._palette_seed,
        )
        self._palette_seed += 1

        for item, rgb in zip(targets, new_colors):
            item.r, item.g, item.b = rgb

        self.refresh_list(preserve_scroll=True)

    def display_off_click(self, sender, args):
        self.result_action = "off"
        self.Close()

    def cancel_click(self, sender, args):
        self.result_action = None
        self.Close()

    def apply_click(self, sender, args):
        self.result_action = "apply"
        self.Close()


def main():
    doc = revit.doc
    if doc is None or doc.IsFamilyDocument:
        forms.alert(
            "Open a workshared project document to use Display Worksets.",
            title="Revo - Display Worksets",
        )
        script.exit()

    if doc.IsReadOnly:
        forms.alert(
            "This document is read-only. Worksharing Display Settings cannot be modified.",
            title="Revo - Display Worksets",
        )
        script.exit()

    if not doc.IsWorkshared:
        forms.alert(
            "This project is not workshared. Enable Worksharing to use Display Worksets.",
            title="Revo - Display Worksets",
        )
        script.exit()

    active_view = doc.ActiveView
    if active_view is None or active_view.IsTemplate or active_view.ViewType not in SUPPORTED_VIEW_TYPES:
        forms.alert(
            "Switch to a graphical model view (Floor Plan, 3D, Section, Elevation, etc.).",
            title="Revo - Display Worksets",
        )
        script.exit()

    user_worksets = list(
        FilteredWorksetCollector(doc)
        .OfKind(WorksetKind.UserWorkset)
        .ToWorksets()
    )
    if not user_worksets:
        forms.alert("No user worksets found in this document.", title="Revo - Display Worksets")
        script.exit()

    ws_counts = {}
    for ws in user_worksets:
        ws_counts[ws.Id.IntegerValue] = 0

    view_elements = (
        FilteredElementCollector(doc, active_view.Id)
        .WhereElementIsNotElementType()
        .ToElements()
    )
    for el in view_elements:
        try:
            if el.Category is None:
                continue
            ws_id = el.WorksetId
            if ws_id and ws_id != WorksetId.InvalidWorksetId:
                ws_int = ws_id.IntegerValue
                if ws_int in ws_counts:
                    ws_counts[ws_int] += 1
        except Exception:
            continue

    user_worksets.sort(
        key=lambda w: (ws_counts[w.Id.IntegerValue] == 0, w.Name.lower())
    )

    ws_settings = (
        FilteredElementCollector(doc)
        .OfClass(WorksharingDisplaySettings)
        .FirstElement()
    )
    try:
        current_mode = active_view.GetWorksharingDisplayMode()
        is_mode_on = current_mode == WorksharingDisplayMode.Worksets
    except Exception:
        is_mode_on = False

    is_dark = is_revit_dark_theme()
    theme = DARK_THEME if is_dark else LIGHT_THEME

    # Read existing valid colors first so fallback defaults never collide with them
    existing_data = []
    reserved_init = set()
    missing_color_count = 0

    for ws in user_worksets:
        count = ws_counts[ws.Id.IntegerValue]
        rgb = None
        is_selected = count > 0

        if ws_settings is not None:
            try:
                graphic = ws_settings.GetGraphicOverrides(ws.Id)
                if graphic is not None:
                    if graphic.LineColor and graphic.LineColor.IsValid:
                        c = graphic.LineColor
                        rgb = (int(c.Red), int(c.Green), int(c.Blue))
                    if is_mode_on:
                        is_selected = bool(graphic.IsApplied)
            except Exception:
                pass

        if rgb is not None:
            reserved_init.add(rgb)
        else:
            missing_color_count += 1

        existing_data.append((ws, count, rgb, is_selected))

    fallback_colors = generate_unique_colors(
        missing_color_count, reserved_rgbs=reserved_init, seed_index=0
    )
    fallback_iter = iter(fallback_colors)

    items = []
    for ws, count, rgb, is_selected in existing_data:
        final_rgb = rgb if rgb is not None else next(fallback_iter)
        items.append(WorksetItem(ws.Id, ws.Name, count, final_rgb, is_selected, theme))

    window = DisplayWorksetsWindow("ui.xaml", active_view.Name, is_mode_on, items, is_dark)
    window.ShowDialog()

    if not window.result_action:
        return

    if window.result_action == "off":
        try:
            with revit.Transaction("Worksharing Display Off"):
                active_view.SetWorksharingDisplayMode(WorksharingDisplayMode.Off)
        except Exception as ex:
            forms.alert(
                "Could not turn off Worksharing Display in this view.\n\n{}".format(ex),
                title="Revo - Display Worksets",
            )
        return

    if window.result_action == "apply":
        try:
            with revit.Transaction("Display Worksets"):
                ws_settings = WorksharingDisplaySettings.GetOrCreateWorksharingDisplaySettings(doc)
                for item in items:
                    graphic = WorksharingDisplayGraphicSettings(
                        bool(item.IsSelected),
                        item.get_revit_color(),
                    )
                    ws_settings.SetGraphicOverrides(item.workset_id, graphic)

                active_view.SetWorksharingDisplayMode(WorksharingDisplayMode.Worksets)
        except Exception as ex:
            forms.alert(
                "Could not apply Worksharing Display Settings.\n\n{}".format(ex),
                title="Revo - Display Worksets",
            )


if __name__ == "__main__":
    main()