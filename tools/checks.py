"""Check the packaged SVGs, color scheme, and contrast without a desktop session."""

import json
from configparser import ConfigParser
from pathlib import Path
from xml.etree import ElementTree

from PyQt6.QtCore import QRectF, QSettings
from PyQt6.QtGui import QColor, QImage, QImageReader, QPainter
from PyQt6.QtSvg import QSvgRenderer

root = Path(__file__).resolve().parents[1]
name = "Spirit"
theme = root / "kvantum" / name
plasma = root / "plasma" / name
aurorae = root / "aurorae" / name
login = root / "sddm" / name
wallpaper = root / "wallpapers" / name
desktop = ConfigParser(interpolation=None)
desktop.read(aurorae / "metadata.desktop")
assert desktop["Desktop Entry"]["Name"] == name
assert desktop["Desktop Entry"]["X-KDE-PluginInfo-Name"] == name
desktop.read(login / "metadata.desktop")
greeter = desktop["SddmGreeterTheme"]
assert greeter["Theme-Id"] == greeter["Name"] == name
assert greeter["QtVersion"] == "6"
assert (login / greeter["MainScript"]).is_file()
assert QImageReader(str(login / greeter["Screenshot"])).canRead()
settings = ConfigParser(interpolation=None)
settings.read(login / greeter["ConfigFile"])
background = login / settings["General"]["background"]
reader = QImageReader(str(background))
assert reader.canRead()
size = reader.size()
art = wallpaper / "contents/images" / f"{size.width()}x{size.height()}.png"
assert art.read_bytes() == background.read_bytes()
splash = root / "look-and-feel" / "org.zenden.spirit"
startup = json.loads((splash / "metadata.json").read_text())
assert startup["KPackageStructure"] == "Plasma/LookAndFeel"
assert startup["KPlugin"]["Id"] == splash.name
assert startup["KPlugin"]["Name"] == name
assert QImageReader(str(splash / "contents/previews/splash.png")).canRead()
scene = splash / "contents/splash"
assert (scene / "Spirit.png").read_bytes() == art.read_bytes()
assert (scene / "sunrise.svg").read_bytes() == (login / "sunrise.svg").read_bytes()
assert (scene / "Splash.qml").is_file()
assert json.loads((wallpaper / "metadata.json").read_text())["KPlugin"]["Id"] == name
assert (login / "sunrise.svg").read_bytes() == (
    root / "icons/spirit-sunrise.svg"
).read_bytes()
buttons = {
    "alldesktops",
    "appmenu",
    "close",
    "help",
    "keepabove",
    "keepbelow",
    "maximize",
    "minimize",
    "restore",
    "shade",
}
states = {
    "active",
    "inactive",
    "hover",
    "hover-inactive",
    "pressed",
    "pressed-inactive",
    "deactivated",
    "deactivated-inactive",
}
metadata = json.loads((aurorae / "metadata.json").read_text())
assert metadata["KPackageStructure"] == "KWin/Aurorae"
assert metadata["KPlugin"]["Id"] == metadata["KPlugin"]["Name"] == name
assert {f.stem for f in aurorae.glob("*.svg")} == buttons | {"decoration"}
layout = ConfigParser()
layout.read(aurorae / (name + "rc"))
scheme = ConfigParser(interpolation=None)
scheme.read(theme / (name + ".colors"))
assert scheme["General"]["ColorScheme"] == name
assert scheme["General"]["Name"] == name
meta = json.loads((plasma / "metadata.json").read_text())
assert meta["KPlugin"]["Id"] == name
assert meta["KPlugin"]["Name"] == name
shell = ConfigParser(interpolation=None)
shell.read(plasma / "colors")
selection = shell["Colors:Selection"]
assert shell.sections() == scheme.sections()
for section in scheme.sections():
    if section != "Colors:Selection":
        assert shell[section] == scheme[section], section
count = 0
for file in [
    theme / (name + ".svg"),
    *plasma.rglob("*.svg"),
    *aurorae.glob("*.svg"),
    root / "icons/spirit-sunrise.svg",
]:
    renderer = QSvgRenderer(str(file))
    assert renderer.isValid(), file
    elements = ElementTree.parse(file).getroot()
    ids = [e.attrib["id"] for e in elements.iter() if "id" in e.attrib]
    assert len(ids) == len(set(ids)), file
    is_button = file.parent == aurorae and file.stem in buttons
    if is_button:
        assert set(ids) == {state + "-center" for state in states}, file
    elif file.parent == aurorae:
        for prefix in ("decoration", "decoration-inactive", "mask"):
            assert prefix + "-center" in ids, prefix
            top = renderer.boundsOnElement(prefix + "-top")
            assert top.height() == sum(
                layout.getint("Layout", k)
                for k in (
                    "PaddingTop",
                    "TitleEdgeTop",
                    "TitleHeight",
                    "TitleEdgeBottom",
                )
            ), prefix
            # No divider or focus mark should touch the bottom of the title bar.
            for side in ("top", "topleft", "topright"):
                group = elements.find(f"./*[@id='{prefix}-{side}']")
                for bar in group.findall("{*}rect"):
                    if float(bar.get("height")) <= 2:
                        assert (
                            float(bar.get("y")) + float(bar.get("height"))
                            < top.height()
                        ), (prefix, side)
    for e in elements:
        if "id" not in e.attrib:
            continue
        key = e.attrib["id"]
        assert (
            renderer.elementExists(key) and renderer.boundsOnElement(key).isValid()
        ), (file, key)
        if is_button:
            bounds = renderer.boundsOnElement(key)
            assert bounds.width() == layout.getint("Layout", "ButtonWidth"), (file, key)
            assert bounds.height() == layout.getint("Layout", "ButtonHeight"), (
                file,
                key,
            )
        elif key == "center" or key.endswith("-center"):
            for side in (
                "top",
                "bottom",
                "left",
                "right",
                "topleft",
                "topright",
                "bottomleft",
                "bottomright",
            ):
                assert key[:-6] + side in ids, (file, key, side)
        count += 1
print(count, "SVG elements")


def check_corners(file, prefixes):
    """Only the outside vertex should be transparent in each filled tile."""
    svg = QSvgRenderer(str(file))
    image = QImage(40, 40, QImage.Format.Format_ARGB32_Premultiplied)
    corners = {
        "topleft": (0, 0),
        "topright": (39, 0),
        "bottomright": (39, 39),
        "bottomleft": (0, 39),
    }
    for prefix in prefixes:
        for corner in corners:
            key = prefix + corner
            image.fill(0)
            painter = QPainter(image)
            svg.render(painter, key, QRectF(image.rect()))
            painter.end()
            for vertex, (x, y) in corners.items():
                transparent = image.pixelColor(x, y).alpha() == 0
                assert transparent == (corner == vertex), (file, key, vertex)


check_corners(
    theme / (name + ".svg"),
    ["field-normal-", "menu-normal-", "view-normal-", "tooltip-normal-"],
)
check_corners(plasma / "widgets/tasks.svg", ["hover-", "progress-"])
for axis in ("horizontal", "vertical"):
    check_corners(
        plasma / f"widgets/bar_meter_{axis}.svg", ["bar-active-", "bar-inactive-"]
    )
check_corners(plasma / "widgets/lineedit.svg", ["base-"])
for panel in plasma.rglob("panel-background.svg"):
    check_corners(panel, ["", "thick-", "mask-"])
    check_corners(panel.parent / "tooltip.svg", ["", "mask-"])
    check_corners(panel.parent.parent / "dialogs/background.svg", ["", "mask-"])
print("Rounded corners and masks passed")


for file in [
    theme / (name + ".kvconfig"),
    theme / (name + ".colors"),
    plasma / "plasmarc",
    aurorae / (name + "rc"),
]:
    config = ConfigParser(interpolation=None, strict=True)
    with file.open() as stream:
        config.read_file(stream)
    s = QSettings(str(file), QSettings.Format.IniFormat)
    assert s.allKeys() and s.status() == QSettings.Status.NoError
    if file == theme / (name + ".kvconfig"):
        colors = config["GeneralColors"]


def luminance(c):
    values = [b / 255 for b in c]
    return sum(
        w * (a / 12.92 if a <= 0.04045 else ((a + 0.055) / 1.055) ** 2.4)
        for a, w in zip(values, [0.2126, 0.7152, 0.0722])
    )


def rgb(key):
    return bytes.fromhex(colors[key + ".color"].lstrip("#"))


def check(text, bg):
    ratio = (luminance(rgb(text)) + 0.05) / (luminance(bg) + 0.05)
    print(text, "over", bytes(bg).hex(), round(ratio, 2))
    assert ratio >= 4.5


for text in ["window.text", "highlight.text"]:
    check(text, rgb("window"))
    # Worst case for the windows, a solid white background.
    window = ElementTree.parse(theme / (name + ".svg")).find(
        ".//*[@id='window-normal']"
    )[0]
    alpha = float(window.attrib["fill-opacity"])
    check(text, [round(v * alpha + 255 * (1 - alpha)) for v in rgb("window")])
check("highlight.text", rgb("highlight"))
check("text", rgb("base"))


def check_progress(widget, prefixes):
    svg = QSvgRenderer(str(plasma / "widgets" / (widget + ".svg")))
    image = QImage(12, 12, QImage.Format.Format_ARGB32_Premultiplied)
    for prefix in prefixes:
        image.fill(0)
        painter = QPainter(image)
        svg.render(painter, prefix + "-center", QRectF(image.rect()))
        painter.end()
        assert image.pixelColor(6, 6) == QColor("#f2c14e"), (widget, prefix)


check_progress(
    "tasks", ["progress", "north-progress", "west-progress", "east-progress"]
)
for axis in ("horizontal", "vertical"):
    check_progress("bar_meter_" + axis, ["bar-active"])

# Match the transfer graph's Qt.lighter(highlightColor, 1.5) and check selected text.
highlight = QColor(*map(int, selection["BackgroundNormal"].split(",")))
assert highlight.lighter(150).name() == "#ffc13f"
for key, value in selection.items():
    if key.startswith("foreground"):
        text = tuple(map(int, value.split(",")))
        assert (luminance(highlight.getRgb()[:3]) + 0.05) / (
            luminance(text) + 0.05
        ) >= 4.5, key
print("Plasma progress colors and selection contrast passed")
