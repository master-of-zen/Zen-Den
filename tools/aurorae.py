"""Build the KWin window decoration using Spirit's widget palette."""

from pathlib import Path

from kvantum import (
    control_radius,
    fg,
    gold,
    ink,
    line,
    name,
    off,
    path,
    rect,
    soft,
    surface_radius,
    window_opacity,
)

theme = Path(__file__).resolve().parents[1] / "aurorae" / name
theme.mkdir(parents=True, exist_ok=True)
pad = 14
radius = surface_radius
size = 24
edge = 4
height = size + 2 * edge


def rgb(color):
    return ",".join(map(str, bytes.fromhex(color[1:])))


(theme / f"{name}rc").write_text(f"""[General]
ActiveTextColor={rgb(fg)}
InactiveTextColor={rgb(soft)}
TitleAlignment=Center
TitleVerticalAlignment=Center
UseTextShadow=false
Animation=90
Shadow=true

[Layout]
BorderLeft=0
BorderRight=0
BorderBottom=0
TitleEdgeTop={edge}
TitleEdgeBottom={edge}
TitleEdgeLeft=8
TitleEdgeRight=8
TitleEdgeTopMaximized=2
TitleEdgeBottomMaximized=2
TitleEdgeLeftMaximized=4
TitleEdgeRightMaximized=4
TitleBorderLeft=6
TitleBorderRight=6
TitleHeight={size}
ButtonWidth={size}
ButtonHeight={size}
ButtonMarginTop=0
ButtonMarginTopMaximized=0
ButtonSpacing=4
ExplicitButtonSpacer=8
PaddingTop={pad}
PaddingBottom={pad}
PaddingLeft={pad}
PaddingRight={pad}
""")


def write(stem, width, height, elements):
    header = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
    (theme / f"{stem}.svg").write_text("\n".join([header, *elements, "</svg>", ""]))


def tile(key, x, y, w, h, art):
    # KSvg derives the tile's dimensions from its painted bounds.
    return f'<g id="{key}" transform="translate({x} {y})">{rect(w, h, ink, 0)}{art}</g>'


glyphs = {
    "minimize": "M6.5 15.5H17.5",
    "maximize": "M8 6.5H16Q17.5 6.5 17.5 8V16Q17.5 17.5 16 17.5H8Q6.5 17.5 6.5 16V8Q6.5 6.5 8 6.5Z",
    "restore": "M6.5 9.5H14.5V17.5H6.5Z M9.5 6.5H17.5V14.5",
    "close": "M7 7L17 17M7 17L17 7",
    "keepabove": "M6 15L12 9L18 15M7 5.5H17",
    "keepbelow": "M6 9L12 15L18 9M7 18.5H17",
    "alldesktops": "M8 6H16M9.5 6V11L7 14H17L14.5 11V6M12 14V19",
    "shade": "M6 7H18M7 16L12 11L17 16",
    "help": "M8.5 9C8.5 4 16 4 16 9C16 12 12 11.5 12 14.5M12 18V18.3",
    "appmenu": "M5.5 7H18.5M5.5 12H18.5M5.5 17H18.5",
}
for button, glyph in glyphs.items():
    accent = "#ff9185" if button == "close" else gold
    tiles = []
    for row, inactive in enumerate([False, True]):
        states = {
            "inactive" if inactive else "active": (off if inactive else fg, ""),
            "hover": (accent, rect(22, 22, accent, 0.13, 1, 1, control_radius)),
            "pressed": (ink, rect(22, 22, accent, 1, 1, 1, control_radius)),
            "deactivated": ("#697977", ""),
        }
        for col, (state, (color, back)) in enumerate(states.items()):
            if inactive and col:
                state += "-inactive"
            tiles.append(
                tile(
                    state + "-center",
                    col * size,
                    row * size,
                    size,
                    size,
                    back + line(glyph, color, 1.5),
                )
            )
    write(button, 4 * size, 2 * size, tiles)


def corner(x, y, w, h, r, top):
    if top:
        return f"M{x} {y + h}V{y + r}Q{x} {y} {x + r} {y}H{x + w}V{y + h}Z"
    return f"M{x} {y}V{y + h - r}Q{x} {y + h} {x + r} {y + h}H{x + w}V{y}Z"


# Mirror the two left corners for exact continuity around the frame.
def piece(side, w, h, spread, color, alpha):
    margin = pad - spread
    r = radius + spread
    if side == "center":
        return rect(w, h, color, alpha)
    if side == "top":
        return rect(w, h - margin, color, alpha, 0, margin)
    if side == "bottom":
        return rect(w, spread, color, alpha) if spread else ""
    if side in ("left", "right"):
        return (
            rect(spread, h, color, alpha, margin if side == "left" else w - pad)
            if spread
            else ""
        )
    top = side.startswith("top")
    shape = corner(
        margin, margin if top else 0, w - margin, h - margin, r if top else spread, top
    )
    art = path(shape, color, alpha) if top or spread else ""
    return (
        f'<g transform="translate({w} 0) scale(-1 1)">{art}</g>'
        if side.endswith("right")
        else art
    )


def frame(side, w, h, mode):
    if mode == "mask":
        return piece(side, w, h, 0, "#000000", 1)
    active = mode == "decoration"
    art = ""
    transmission = 1.0
    if side != "center":
        for i in range(pad - 1, 0, -1):
            opacity = round((0.062 if active else 0.036) * (1 - i / pad) ** 2, 4)
            art += piece(side, w, h, i, ink, opacity)
            transmission *= 1 - opacity
    # The shadow extends under the title. Match Kvantum's 79% ink after
    # compositing, including when the inactive shadow is lighter.
    alpha = round(1 - (1 - window_opacity) / transmission, 5)
    art += piece(side, w, h, 0, ink, alpha)
    # Keep the focus cue inside the title bar, clear of the window content.
    if active and side == "topleft":
        art += rect(16, 2, gold, 1, pad + 12, h - 4, 1)
    return art


tiles = []
widths = (pad + 36, 32, pad + 36)
heights = (pad + height, 32, pad)
for row, mode in enumerate(["decoration", "decoration-inactive", "mask"]):
    for j, vertical in enumerate(["top", "", "bottom"]):
        for i, horizontal in enumerate(["left", "", "right"]):
            side = vertical + horizontal or "center"
            w, h = widths[i], heights[j]
            tiles.append(
                tile(
                    mode + "-" + side,
                    sum(widths[:i]),
                    row * sum(heights) + sum(heights[:j]),
                    w,
                    h,
                    frame(side, w, h, mode),
                )
            )
write("decoration", sum(widths), 3 * sum(heights), tiles)
