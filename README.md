# 40-K(art)

Eight factions. Tiny wheels. Big galaxy.

A lighthearted Warhammer-inspired kart racer built on SuperTuxKart: oversized
faction drivers, absurdly small vehicles, eight themed worlds, faction voices,
40K-styled pickups and weapons, and an original faction soundtrack.

![40-K(art) main menu](mods/previews/interface/menu.png)

Start with `./tools/mod/play.sh`, or launch **40-K(art)** from the desktop
application launcher. Choose **Race**, **Faction Circuit**, or **Split-screen**.
Only the eight faction racers are available in selection and random AI grids.

See [the mod guide](mods/README.md) for the complete roster, tracks, soundtrack,
editable sources, build commands and validation tools. This is an unofficial fan
project; Warhammer is a Games Workshop property. SuperTuxKart engine credits and
original asset licenses are retained.

## Hardware Requirements
Any hardware that supports OpenGL >= 3.3 or OpenGL ES >= 3.0 should be able to run SuperTuxKart. For Android, Android 5.0 or greater is required.

This includes dedicated GPUs from Nvidia or AMD released after 2010, integrated GPUs released after 2012 and Android phones released after 2014.

The game will run on some very weak devices, but a better GPU allows to run smoothly using higher quality graphics and a higher resolution, and a better CPU helps to keep a smooth playing experience in online multiplayer.

Please check the "What are the hardware requirements?" question in our [FAQ](https://supertuxkart.net/FAQ) for more information.

## License
The software is released under the GNU General Public License (GPL) which can be found in the file [`COPYING`](/COPYING) in the same directory as this file.

---

## Building from source

Building instructions can be found in [`INSTALL.md`](/INSTALL.md)

## Contributing code

**To contribute code to the official STK repository, please review the ['How to contribute code'](https://supertuxkart.net/How_to_contribute_code) guide.** It contains important guidelines to make the process smoother and maximize the chances that your contribution is accepted.

## 3D coordinates
A reminder for those who are looking at the code and 3D models:

SuperTuxKart: X right, Y up, Z forwards

Blender: X right, Y forwards, Z up

The export utilities perform the needed transformation, so in Blender you just work with the XY plane as ground, and things will appear fine in STK (using XZ as ground in the code, obviously).
