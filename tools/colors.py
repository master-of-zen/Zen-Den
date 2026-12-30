from kvantum import base, directory, fg, gold, ink, name, off, sel, teal


def rgb(color):
    return ",".join(str(v) for v in bytes.fromhex(color[1:]))


header = f"""[General]
ColorScheme={name}
Name={name}
shadeSortColumn=true

[KDE]
contrast=4

[ColorEffects:Disabled]
Color=11,22,28
ColorAmount=0
ColorEffect=0
ContrastAmount=0.5
ContrastEffect=1
IntensityAmount=0
IntensityEffect=0

[ColorEffects:Inactive]
Enable=false
ChangeSelectionColor=false

"""
groups = {}
for key, bg, alt in [
    ("Window", ink, "#182627"),
    ("Button", "#1c2c31", "#2d3b3d"),
    ("View", base, "#142329"),
    ("Selection", sel, "#3d3626"),
    ("Tooltip", ink, base),
    ("Header", ink, "#182627"),
    ("Header][Inactive", ink, "#182627"),
    ("Complementary", base, ink),
]:
    groups[key] = {
        "BackgroundNormal": bg,
        "BackgroundAlternate": alt,
        "DecorationFocus": gold,
        "DecorationHover": "#efce83",
        "ForegroundNormal": gold if key == "Selection" else fg,
        "ForegroundActive": gold,
        "ForegroundInactive": off,
        "ForegroundLink": teal,
        "ForegroundVisited": "#bcbcec",
        "ForegroundNegative": "#ff8b82" if key == "Selection" else "#e8665e",
        "ForegroundNeutral": "#e9a13b",
        "ForegroundPositive": "#7bc96f",
    }

footer = f"""[WM]
activeBackground={rgb(ink)}
activeForeground={rgb(fg)}
activeBlend={rgb(fg)}
inactiveBackground={rgb(ink)}
inactiveForeground={rgb(off)}
inactiveBlend={rgb(off)}
"""


def render(selection=None):
    out = header
    for key, fields in groups.items():
        if key == "Selection" and selection:
            fields = fields | selection
        out += f"[Colors:{key}]\n"
        out += "".join(f"{k}={rgb(v)}\n" for k, v in fields.items()) + "\n"
    return out + footer


(directory / (name + ".colors")).write_text(render())
