"""Build and package Spirit."""

from pathlib import Path
from tarfile import open as open_tar
from zipfile import ZIP_DEFLATED, ZipFile

import colors

import aurorae
import plasma

root = Path(__file__).resolve().parents[1]
out = root / "packages"
out.mkdir(exist_ok=True)
login = root / "sddm" / "Spirit"
wallpaper = root / "wallpapers" / "Spirit"
splash = root / "look-and-feel" / "org.zenden.spirit"
obsidian = root / "obsidian" / "Spirit"
targets = [
    obsidian,
    colors.directory,
    plasma.theme,
    aurorae.theme,
    root / "icons",
    login,
    wallpaper,
    splash,
]


def resources(folder):
    for file in sorted(folder.rglob("*")):
        if file.is_file() and file.suffix in {
            ".css",
            ".kvconfig",
            ".svg",
            ".colors",
            ".json",
            ".desktop",
            ".qml",
            ".conf",
            ".png",
            "",
        }:
            yield file


with ZipFile(out / "Spirit.zip", "w", compression=ZIP_DEFLATED) as package:
    for folder in targets:
        for file in resources(folder):
            package.write(file, file.relative_to(root))
    for doc in ["LICENSE", "README.md"]:
        package.write(root / doc, doc)
print(package.filename)

with ZipFile(out / "Spirit-Aurorae.zip", "w", compression=ZIP_DEFLATED) as decoration:
    for file in resources(aurorae.theme):
        decoration.write(file, file.relative_to(aurorae.theme.parent))
    decoration.write(root / "LICENSE", "Spirit/LICENSE")
print(decoration.filename)

with ZipFile(out / "Spirit-Splash.zip", "w", compression=ZIP_DEFLATED) as startup:
    for file in resources(splash):
        startup.write(file, file.relative_to(splash.parent))
    startup.write(root / "LICENSE", f"{splash.name}/LICENSE")
print(startup.filename)

with open_tar(out / "Spirit-SDDM.tar.gz", "w:gz") as greeter:
    greeter.add(login, arcname="Spirit", recursive=False)
    for file in resources(login):
        greeter.add(file, arcname=str(file.relative_to(login.parent)))
    greeter.add(root / "LICENSE", arcname="Spirit/LICENSE")
print(greeter.name)

with ZipFile(out / "Spirit-Obsidian.zip", "w", compression=ZIP_DEFLATED) as notes:
    for file in resources(obsidian):
        notes.write(file, file.relative_to(obsidian.parent))
    notes.write(root / "LICENSE", "Spirit/LICENSE")
print(notes.filename)
