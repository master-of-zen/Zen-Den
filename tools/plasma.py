"""Generate the Plasma SVG parts from the Kvantum palette."""

from pathlib import Path

import colors

from kvantum import (
    control_radius,
    fg,
    gold,
    ink,
    line,
    menu_radius,
    name,
    rect,
    rounded_corner,
    soft,
    surface_radius,
)

theme = Path(__file__).resolve().parents[1] / "plasma" / name
# Plasma's transfer chart fills with Qt.lighter(highlightColor, 1.5).
# Amber gives a saturated #ffc13f fill while apps retain dark selections.
selection = {
    "BackgroundNormal": "#d49000",
    "BackgroundAlternate": gold,
    "ForegroundNormal": ink,
    "ForegroundActive": ink,
    "ForegroundInactive": "#283338",
    "ForegroundLink": "#003337",
    "ForegroundVisited": "#30214e",
    "ForegroundNegative": "#500d12",
    "ForegroundNeutral": "#412600",
    "ForegroundPositive": "#06340c",
}
(theme / "colors").write_text(colors.render(selection))
transparent = (ink, 0)
accent = (gold, 1)
faint = (soft, 0.39)
light = (gold, 0.72)


class Sheet:
    """Each element has independent bounds so KSvg can stretch its nine pieces."""

    def __init__(self, file):
        self.file = theme / (file + ".svg")
        self.elements = {}
        self.defs = []

    def put(self, key, body):
        assert key not in self.elements
        self.elements[key] = body

    def save(self):
        self.file.parent.mkdir(parents=True, exist_ok=True)
        rows = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="320" height="{((len(self.elements) + 9) // 10) * 32}">'
        ]
        if self.defs:
            rows += ["<defs>", *self.defs, "</defs>"]
        for i, (key, body) in enumerate(self.elements.items()):
            rows.append(
                f'<g id="{key}" transform="translate({i % 10 * 32} {i // 10 * 32})">{body}</g>'
            )
        self.file.write_text("\n".join(rows + ["</svg>", ""]))

    def frame(
        self,
        prefix="",
        bg=transparent,
        mark=None,
        n=4,
        margin=None,
        side="bottom",
        fade=False,
        radius=control_radius,
    ):
        p = prefix + "-" if prefix else ""
        self.put(p + "center", rect(12, 12, *bg))
        for pos in ("top", "bottom", "left", "right"):
            horizontal = pos in ("top", "bottom")
            w, h = (12, n) if horizontal else (n, 12)
            body = rect(w, h, *bg)
            if fade:
                axis = "y" if horizontal else "x"
                a, b = (0, 1) if pos in ("top", "left") else (1, 0)
                key = p + "fade-" + pos
                self.defs.append(
                    f'<linearGradient id="{key}" x1="{a if axis == "x" else 0}" x2="{b if axis == "x" else 0}" y1="{a if axis == "y" else 0}" y2="{b if axis == "y" else 0}"><stop offset="0" stop-color="{bg[0]}" stop-opacity="0.33"/><stop offset="1" stop-color="{bg[0]}" stop-opacity="{bg[1]}"/></linearGradient>'
                )
                body = rect(w, h, "url(#" + key + ")")
            if mark and side == pos:
                t = 2 if mark == accent else 1
                body += rect(
                    w if horizontal else t,
                    t if horizontal else h,
                    *mark,
                    w - t if pos == "right" else 0,
                    h - t if pos == "bottom" else 0,
                )
            self.put(p + pos, body)
            if margin:
                self.put(p + "hint-" + pos + "-margin", rect(margin, margin, "#ff00ff"))
        if fade:
            self.defs.append(
                f'<radialGradient id="{p}corner" cx="1" cy="1" r="1"><stop offset="0" stop-color="{bg[0]}" stop-opacity="{bg[1]}"/><stop offset="1" stop-color="{bg[0]}" stop-opacity="0.33"/></radialGradient>'
            )
        for corner, angle in [
            ("topleft", 0),
            ("topright", 90),
            ("bottomright", 180),
            ("bottomleft", 270),
        ]:
            fill = (f"url(#{p}corner)", 1) if fade else bg
            body = rounded_corner(n, radius, *fill) if fill[1] else rect(n, n, *fill)
            self.put(
                p + corner, f'<g transform="rotate({angle} {n / 2} {n / 2})">{body}</g>'
            )


for folder, opacity in [
    ("", 0.79),
    ("translucent/", 0.79),
    ("solid/", 1),
    ("opaque/", 1),
]:
    panel = Sheet(folder + "widgets/panel-background")
    for prefix, margin in [("", 4), ("thick", 8)]:
        panel.frame(
            prefix,
            (ink, opacity),
            n=10,
            margin=margin,
            fade=opacity < 1,
            radius=surface_radius,
        )
    panel.frame("mask", ("#000000", 1), n=10, radius=surface_radius)
    panel.save()
    for target in ["dialogs/background", "widgets/background", "widgets/tooltip"]:
        sheet = Sheet(folder + target)
        a = 1 if opacity == 1 else 0.93 if "tooltip" in target else 0.86
        radius = menu_radius if "tooltip" in target else surface_radius
        sheet.frame(bg=(ink, a), n=8, margin=8, radius=radius)
        sheet.frame("mask", ("#000000", 1), n=8, radius=radius)
        if target == "widgets/background":
            sheet.frame("toolbutton-pressed", mark=accent)
        sheet.save()

tasks = Sheet("widgets/tasks")
tabs = Sheet("widgets/tabbar")
for prefix, side in [
    ("south", "bottom"),
    ("north", "top"),
    ("west", "left"),
    ("east", "right"),
]:
    tabs.frame(prefix + "-active-tab", mark=accent, n=4, margin=5, side=side)
    for state, c in [
        ("normal", (fg, 0.63)),
        ("minimized", (soft, 0.32)),
        ("focus", accent),
        ("hover", light),
        ("attention", ("#e9a13b", 1)),
        ("progress", accent),
    ]:
        key = state if prefix == "south" else prefix + "-" + state
        bg = (
            (gold, 0.09)
            if state == "hover"
            else ("#e9a13b", 0.18)
            if state == "attention"
            else accent
            if state == "progress"
            else transparent
        )
        tasks.frame(key, bg, c, n=9, margin=4, side=side)
tasks.save()
tabs.save()
for axis in ("horizontal", "vertical"):
    meter = Sheet("widgets/bar_meter_" + axis)
    meter.frame("bar-inactive", (soft, 0.26), n=2)
    meter.frame("bar-active", accent, n=2)
    meter.put("hint-bar-size", rect(6, 6, ink))
    meter.save()

for f, entries in {
    "viewitem": {
        "normal": None,
        "selected": accent,
        "hover": light,
        "selected+hover": accent,
    },
    "listitem": {"normal": None, "section": faint, "hover": light, "pressed": accent},
    "button": {
        "normal": faint,
        "hover": light,
        "focus": accent,
        "pressed": accent,
        "toolbutton-hover": light,
        "toolbutton-focus": accent,
        "toolbutton-pressed": accent,
        "shadow": None,
    },
    "lineedit": {"base": faint, "focus": accent, "hover": light, "focusframe": accent},
    "menubaritem": {"normal": None, "hover": light, "pressed": accent},
    "pager": {"normal": faint, "active": accent, "hover": light},
    "frame": {"sunken": None, "plain": None, "raised": None},
    "toolbar": {"": None},
    "plasmoidheading": {"header": None, "footer": None},
    "translucentbackground": {"": None},
}.items():
    sheet = Sheet("widgets/" + f)
    for key, c in entries.items():
        bg = transparent
        if key == "base":
            bg = (ink, 0.24)
        if f == "pager":
            bg = (gold, 0.23) if key == "active" else (fg, 0.09)
        if f == "translucentbackground":
            bg = (ink, 0.80)
        sheet.frame(
            key,
            bg,
            c,
            n=4,
            margin=5 if f in ("button", "lineedit", "listitem") else None,
        )
    if f == "lineedit":
        sheet.put("hint-focus-over-base", rect(1, 1, ink))
    if f == "button":
        sheet.frame("mask-normal", ("#000000", 1))
    sheet.save()
slider = Sheet("widgets/slider")
slider.frame("groove", (soft, 0.32), n=1)
slider.frame("groove-highlight", accent, n=1)
slider.put("hint-handle-size", rect(18, 18, ink))
for axis in ["vertical", "horizontal"]:
    for state, c, a, r in [
        ("handle", gold, 1, 6),
        ("hover", gold, 0.22, 9),
        ("focus", gold, 0.33, 9),
        ("shadow", ink, 0.35, 7),
    ]:
        slider.put(
            axis + "-slider-" + state,
            rect(18, 18, *transparent) + rect(2 * r, 2 * r, c, a, 9 - r, 9 - r, r),
        )
slider.save()
marks = Sheet("widgets/checkmarks")
marks.put("checkbox", rect(16, 16, *transparent) + line("M3 8L7 12L13 4", gold, 2.2))
marks.put("radiobutton", rect(16, 16, *transparent) + rect(10, 10, gold, 1, 3, 3, 5))
marks.save()
