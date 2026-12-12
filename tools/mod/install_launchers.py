"""Install the main game launcher and remove legacy faction menu entries."""
import argparse
from pathlib import Path
import shutil

CODE = Path(__file__).resolve().parents[2]
LEGACY_FACTIONS = ("macragge", "ork", "eldar", "necron", "chaos", "tau", "guard", "sisters")


def entry(name, comment, command, icon):
    return f"""[Desktop Entry]
Type=Application
Version=1.0
Name={name}
Comment={comment}
Exec={command}
Path={CODE}
Icon={icon}
StartupWMClass=40kart
Terminal=false
Categories=Game;ArcadeGame;
Keywords=40-K(art);Warhammer;Kart;Race;Factions;
StartupNotify=false
PrefersNonDefaultGPU=true
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--install", action="store_true")
    parser.add_argument("--preview", action="store_true",
                        help="Install an independent faction preview with a classic action")
    args = parser.parse_args()
    if args.preview:
        path = CODE.parent / "40kart-preview.desktop"
        command = f'"{CODE}/tools/mod/play.sh"'
        path.write_text(entry(
            "40-K(art) Faction Preview", "Try faction handling in the Training Cup",
            command + " --faction", CODE / "data/warhammer/ui/app-icon.png") +
            f"Actions=Classic;\n\n[Desktop Action Classic]\n"
            f"Name=Classic handling\nExec={command} --classic\n")
        path.chmod(0o755)
        if args.install:
            applications = Path.home() / ".local/share/applications"
            applications.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, applications / path.name)
        print(path)
        return
    path = CODE.parent / "40-K(art).desktop"
    path.write_text(entry(
        "40-K(art)", "Eight factions. Tiny wheels. Big galaxy.",
        f'"{CODE}/tools/mod/play.sh"', CODE / "data/warhammer/ui/app-icon.png"))
    path.chmod(0o755)
    if args.install:
        applications = Path.home() / ".local/share/applications"
        applications.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, applications / "40kart.desktop")
        removed = 0
        for faction in LEGACY_FACTIONS:
            old = applications / f"warhammer-kart-{faction}.desktop"
            if old.exists():
                old.unlink()
                removed += 1
        print(f"40-K(art): main launcher installed; {removed} legacy faction menu entries removed")
    else:
        print("40-K(art): main workspace shortcut generated")


if __name__ == "__main__":
    main()
