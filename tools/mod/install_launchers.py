"""Write relocatable workspace shortcuts; --install also updates the app launcher."""
import argparse
from pathlib import Path
import shutil

CODE = Path(__file__).resolve().parents[2]
FACTIONS = (
    ("Macragge", "Ultramarine", "ultramarine_trike", "Macragge Motor Pool"),
    ("Ork", "Ork Warboss", "ork_scrapbuggy", "Da Scrap Speedway"),
    ("Eldar", "Eldar", "eldar_gravbike", "Spiritstone Gardens"),
    ("Necron", "Necron", "necron_skimmer", "Tombworld Wake-up Call"),
    ("Chaos", "Chaos", "chaos_minidozer", "Warpforge Wrong Turn"),
    ("Tau", "Tau", "tau_monowheel", "Greater Good Spaceport"),
    ("Guard", "Imperial Guard", "guard_scoutwalker", "Last Ration Depot"),
    ("Sisters", "Sisters of Battle", "sister_sidecar", "Saint Celestine's School Run"),
)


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
    args = parser.parse_args()
    launchers = [("40-K(art).desktop", "40kart.desktop", entry(
        "40-K(art)", "Eight factions. Tiny wheels. Big galaxy.",
        f'"{CODE}/tools/mod/play.sh"', CODE / "data/warhammer/ui/app-icon.png"))]
    for shortcut, name, ident, track in FACTIONS:
        launchers.append((f"Play {shortcut}.desktop", f"warhammer-kart-{shortcut.lower()}.desktop", entry(
            "40-K(art) - " + name, "Race all eight factions on " + track,
            f'"{CODE}/tools/mod/race_factions.sh" {ident}', CODE / "data/karts" / ident / "icon.png")))
    for filename, installed_name, contents in launchers:
        path = CODE.parent / filename
        path.write_text(contents)
        path.chmod(0o755)
        if args.install:
            dest = Path.home() / ".local/share/applications" / installed_name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest)
    print("40-K(art):", len(launchers), "shortcuts" + (" installed" if args.install else " generated"))


if __name__ == "__main__":
    main()
