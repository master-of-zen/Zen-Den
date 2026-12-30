from pathlib import Path

name = "Spirit"
directory = Path(__file__).resolve().parents[1] / "kvantum" / name
directory.mkdir(exist_ok=True)
ink, base, fg, gold, teal = "#0b161c", "#0c181d", "#f4f1e8", "#f2c14e", "#5bd1c2"
window_opacity = 0.79
control_radius, menu_radius, surface_radius = 4, 6, 8
soft, muted, off = "#c8d0cb", "#849693", "#94a49f"
sel = "#49402b"
config = []


def section(key, lines):
    config.append("[" + key + "]\n" + lines.strip() + "\n")


section(
    "%General",
    """
author=Zen-Den
comment=Spirit • translucent ink slate and gold underlines
respect_DE=true
left_tabs=true
attach_active_tab=false
joined_inactive_tabs=false
group_toolbar_buttons=false
toolbutton_style=0
composite=true
translucent_windows=true
blurring=true
popup_blurring=true
menu_shadow_depth=0
tooltip_shadow_depth=0
scroll_width=10
scroll_arrows=false
scroll_min_extent=36
inline_spin_indicators=true
spin_button_width=24
slider_width=3
slider_handle_width=14
slider_handle_length=14
check_size=17
spread_progressbar=true
progressbar_thickness=4
animate_states=true
layout_spacing=6
layout_margin=9
button_contents_shift=false
merge_menubar_with_toolbar=false
""",
)
section(
    "GeneralColors",
    f"""
window.color={ink}
base.color={base}
alt.base.color=#142329
button.color=#1c2c31
light.color=#60716f
mid.light.color=#445553
dark.color=#081113
mid.color=#2a3a3b
shadow.color=#070d0e
highlight.color={sel}
inactive.highlight.color=#36382e
tooltip.base.color={ink}
text.color={fg}
window.text.color={fg}
button.text.color={fg}
disabled.text.color={off}
tooltip.text.color={fg}
highlight.text.color={gold}
inactive.highlight.text.color=#ead293
link.color={teal}
link.visited.color=#acb9ea
progress.indicator.text.color={ink}
""",
)
section(
    "Hacks",
    """
transparent_dolphin_view=true
blur_translucent=true
respect_darkness=true
normal_default_pushbutton=false
no_selection_tint=true
""",
)
section("Window", "interior=true\ninterior.element=window")


def widget(
    key,
    element,
    n=4,
    x=4,
    y=2,
    extra="",
    parent="PanelButtonCommand",
    hover=gold,
    press=gold,
    toggle=gold,
    frame=True,
    interior=True,
):
    lines = [] if not parent else ["inherits=" + parent]
    for part, show in [("frame", frame), ("interior", interior)]:
        lines += [part + "=" + str(show).lower(), part + ".element=" + element]
    for side in ("left", "right", "top", "bottom"):
        lines += [
            "frame." + side + "=" + str(n),
            "text.margin." + side + "=" + str(x if side in ["left", "right"] else y),
        ]
    section(
        key,
        "\n".join(lines)
        + f"""
text.margin=true
text.normal.color={fg}
text.focus.color={hover}
text.press.color={press}
text.toggle.color={toggle}
text.shadow={"true" if "text.shadow.color" in extra else "false"}
{extra}""",
    )


widget(
    "PanelButtonCommand",
    "button",
    6,
    7,
    1,
    "indicator.element=arrow\nindicator.size=10\ntext.iconspacing=5",
    None,
    gold,
    gold,
    gold,
)
widget("PanelButtonTool", "tool", 4, 3, 2, "indicator.element=arrow")
shadow = "text.shadow.color=#000000\ntext.shadow.alpha=110\ntext.shadow.xshift=0\ntext.shadow.yshift=1\ntext.shadow.depth=1"
section(
    "ToolbarButton",
    f"inherits=PanelButtonTool\nframe.element=spirit\ninterior.element=spirit\ntext.normal.color={fg}\ntext.toggle.color={gold}\ntext.focus.color={gold}\ntext.press.color={gold}\ntext.shadow=true\n"
    + shadow,
)
widget("Toolbar", "toolbar", 2, 0, 0, "indicator.element=toolbar\nindicator.size=5")
widget("MenuBar", "clear", 1, 0, 0)
widget("MenuBarItem", "spirit", 3, 7, 3, shadow)
widget("Menu", "menu", 7, 1, 1)
widget(
    "MenuItem",
    "spirit",
    3,
    7,
    2,
    "indicator.element=menuitem\nmin_height=25\n" + shadow,
)
widget("ToolTip", "tooltip", 5, 1, 1)
widget("LineEdit", "field", 5, 5, 2, hover=fg)
widget("ComboBox", "field", 5, 6, 2, "indicator.element=arrow", hover=fg)
widget("IndicatorSpinBox", "spin", 2, 1, 1, "indicator.element=arrow\nindicator.size=9")
widget("DropDownButton", "spin", 2, 1, 1, "indicator.element=arrow-down")
widget("Tab", "tab", 5, 9, 2, "indicator.element=tab\nindicator.size=12")
widget("TabFrame", "group", 3, 0, 0)
widget("ToolboxTab", "tab", 4, 6, 2)
widget("GenericFrame", "view", 4, 0, 0, interior=False)
widget("GroupBox", "group", 4, 3, 1, "text.bold=true")
widget("DockTitle", "header", 3, 4, 2, "text.bold=true")
widget("HeaderSection", "header", 3, 6, 2)
widget("ItemView", "item", 3, 4, 1, "min_height=0", hover=fg)
widget("Slider", "track", 2, 0, 0)
widget("SliderCursor", "knob", 0, 0, 0, frame=False)
widget("Progressbar", "trough", 2, 1, 1, "text.bold=false", hover=fg)
widget("ProgressbarContents", "bar", 2, 0, 0)
widget("ScrollbarGroove", "clear", 1, 0, 0)
widget("ScrollbarSlider", "scroll", 5, 0, 0, "indicator.element=grip\nindicator.size=0")
widget(
    "Splitter", "clear", 1, 0, 0, "indicator.element=splitter-grip\nindicator.size=12"
)
widget("Focus", "focus", 2, 0, 0, "frame.patternsize=0", interior=False)
for k, e in [("CheckBox", "checkbox"), ("RadioButton", "radio")]:
    widget(k, e, 1, 4, 2, frame=False, hover=fg, press=fg, toggle=fg)
(directory / (name + ".kvconfig")).write_text("\n".join(config))
parts = {}


def add(id, body):
    assert id not in parts
    parts[id] = body


def rect(w, h, c, a=1, x=0, y=0, r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" fill-opacity="{a}"/>'


def path(d, c, a=1):
    return f'<path d="{d}" fill="{c}" fill-opacity="{a}"/>'


def line(d, c, w=1.6):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def rounded_corner(n, radius, color, alpha=1):
    """Top-left tile with a radius independent of the frame's stretch margins."""
    r = min(radius, n)
    return path(f"M0 {n}V{r}A{r} {r} 0 0 1 {r} 0H{n}V{n}Z", color, alpha)


def tile(id, n, fill, edge=None, under=False, radius=control_radius):
    col, alpha = fill
    border, opacity = edge or fill
    add(id, rect(10, 10, col, alpha))
    t = min(n, 2) if edge == (gold, 1) and under else 1
    for side in ["top", "left", "bottom", "right"]:
        w, h = (10, n) if side in ["top", "bottom"] else (n, 10)
        body = rect(w, h, col, alpha)
        if edge and (not under or side == "bottom"):
            body += rect(
                w if w == 10 else t,
                h if h == 10 else t,
                border,
                opacity,
                w - t if side == "right" else 0,
                h - t if side == "bottom" else 0,
            )
        add(id + "-" + side, body)
    for corner, angle in [
        ("topleft", 0),
        ("topright", 90),
        ("bottomright", 180),
        ("bottomleft", 270),
    ]:
        shape = rounded_corner(n, radius, col, alpha)
        body = f'<g transform="rotate({angle} {n / 2} {n / 2})">{shape}</g>'
        if under and corner.startswith("bottom"):
            # Round only the outside end. The join to the middle tile stays flush.
            cap = t / 2
            start = min(n, 2 + cap)
            end = path(
                f"M{n} {n - t}H{start}a{cap} {cap} 0 0 0 0 {t}H{n}Z",
                border,
                opacity,
            )
            if corner == "bottomright":
                end = f'<g transform="translate({n} 0) scale(-1 1)">{end}</g>'
            body += end
        add(id + "-" + corner, body)


clear = (ink, 0)
quiet = (soft, 0.44)
warm = (gold, 1)
for surface in ("window", "dialog"):
    add(surface + "-normal", rect(16, 16, ink, window_opacity))
tile("menu-normal", 7, (ink, 0.92), radius=menu_radius)
tile("tooltip-normal", 5, (ink, 0.94), radius=menu_radius)
tile("group-normal", 4, clear)
tile("view-normal", 4, (base, 1))
tile("clear-normal", 2, clear)
tile("toolbar-normal", 2, clear)
tile("focus", 2, clear, warm, True)
tile("button-default", 6, clear, warm, True)
add("button-default-indicator", rect(8, 8, ink, 0))
for i, s in enumerate(["normal", "focused", "pressed", "toggled"]):
    state = "-" + s
    for e, n in [
        ("button", 6),
        ("tool", 4),
        ("tab", 5),
        ("field", 5),
        ("item", 3),
        ("spin", 2),
        ("header", 3),
        ("spirit", 4),
    ]:
        idle = (
            quiet
            if e in ("button", "field")
            else (soft, 0.16)
            if e == "header"
            else clear
        )
        edge = [idle, (gold, 0.85), warm, warm][i]
        fill = (ink, 0.26) if e == "field" else (gold, 0.07) if i == 2 else clear
        tile(e + state, n, fill, edge, True)
    tile("scroll" + state, 5, [(soft, 0.4), (soft, 0.8), warm, warm][i])
    add("grip" + state, rect(6, 6, ink, 0))
    add("splitter-grip" + state, rect(2, 8, soft, 0.18 if i == 0 else 0.55))
for e in ["track", "trough", "bar"]:
    tile(e + "-normal", 2, warm if e == "bar" else (soft, 0.26))
tile("track-toggled", 2, warm)
add("track-tick-normal", rect(5, 1, soft, 0.58))
for s, c in [
    ("normal", gold),
    ("focused", "#ffda7e"),
    ("pressed", "#e7ac32"),
    ("disabled", muted),
]:
    add("knob-" + s, rect(16, 16, ink, 0) + rect(12, 12, c, 1, 2, 2, 6))
    for a, d in [
        ("down", "M2 4L6 8L10 4"),
        ("up", "M2 8L6 4L10 8"),
        ("left", "M8 2L4 6L8 10"),
        ("right", "M4 2L8 6L4 10"),
        ("plus", "M2 6H10M6 2V10"),
        ("minus", "M2 6H10"),
    ]:
        add(
            "arrow-" + a + "-" + s,
            rect(12, 12, ink, 0) + line(d, fg if s == "normal" else c, 1.7),
        )
for s in ["normal", "focused"]:
    for e, r in [("radio", 8), ("checkbox", 4)]:
        add(
            e + "-" + s,
            rect(16, 16, gold if s == "focused" else soft, 1, r=r)
            + rect(14, 14, ink, 1, 1, 1, r - 1),
        )
        fill = rect(16, 16, gold if s == "normal" else "#ffda7e", 1, r=r)
        add(
            e + "-checked-" + s,
            fill
            + (
                line("M3.6 8L6.6 11L12.5 4.8", ink, 2)
                if e == "checkbox"
                else rect(8, 8, ink, 1, 4, 4, 4)
            ),
        )
    add("checkbox-tristate-" + s, fill + line("M4 8H12", ink, 2))
for key, w, h in [
    ("menuitem-separator", 18, 1),
    ("toolbar-separator", 1, 16),
    ("toolbar-handle", 2, 14),
    ("header-separator", 1, 14),
]:
    add(
        key,
        rect(10, 10, ink, 0)
        + (
            rect(10, 1, soft, 0.25, 0, 4)
            if key == "menuitem-separator"
            else rect(2, 7, soft, 0.25, 4, 1.5)
        ),
    )
for s in ["normal", "focused", "pressed", "disabled"]:
    add(
        "tab-close-" + s,
        rect(12, 12, ink, 0)
        + line("M3 3L9 9M9 3L3 9", soft if s == "normal" else gold),
    )
rows = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="{((len(parts) + 31) // 32) * 20}">'
]
for i, (id, b) in enumerate(parts.items()):
    rows.append(
        f'<g id="{id}" transform="translate({i % 32 * 20} {i // 32 * 20})">{b}</g>'
    )
(directory / (name + ".svg")).write_text("\n".join(rows + ["</svg>", ""]))
