40-K(art) Windows x64 network test, including all eight faction drivers, vehicles, voices, original music and faction tracks. Built from the same source and base asset revision (18627) as the Linux laptop version.

Install the EXE, then open **40-K(art)** from the desktop or Start menu. Choose **Network → Local networking**. On one computer choose **Create Server**; on the other, select that server and join. Both computers must run this 40-K(art) version. You can also use **Network → Enter server address** with the host's LAN IPv4 address. Default game port: UDP 2759. The installer adds an application-specific inbound UDP rule on Windows private networks; uninstalling removes it.

For internet play, enable **Options → General → Connect to the Internet** and sign in to your online racing account under **Network → Your profile**. Use a server running this same mod. Direct internet hosting may also need UDP port forwarding on the host router.

This is a test prerelease. SHA256SUMS.txt verifies the installer. Full corresponding code and custom assets are in the release tag's source archive; upstream asset and voice credits remain in data/. Your saved game, controls, and audio preferences are retained on upgrade and uninstall.

## Attribution and permission status

40-K(art) is a personal hobby fan project maintained by sthuizen, with no intention of monetisation. It is based on SuperTuxKart (GPL-3.0-or-later code, mixed-license assets). Warhammer 40,000 and associated underlying IP belong to Games Workshop Limited / applicable rights holders. This is not an official or endorsed Games Workshop, Relic or SuperTuxKart product.

See [LICENSE.md](https://github.com/sthuizen/40kart/blob/main/LICENSE.md), [IP_NOTICE.md](https://github.com/sthuizen/40kart/blob/main/IP_NOTICE.md) and [THIRD_PARTY_NOTICES.md](https://github.com/sthuizen/40kart/blob/main/THIRD_PARTY_NOTICES.md). Those documents distinguish original art/music, upstream assets/fonts, libraries and proprietary Dawn of War voices. No redistribution permission for those voice recordings or the underlying Warhammer IP is documented. Attribution and non-commercial intent do not themselves grant permission.

The v0.1.0 installer predates this consolidated notice audit. Its original bytes and source tag are retained. The supplemental notices ZIP, where attached, supplies the later audit and preserved licence texts; it does not modify the binary or retroactively clear permissions. Future installers include these notices under source-and-licenses/.

The maintainer confirmed Windows-host / Omarchy-client LAN play on 7 December 2026. This is a LAN confirmation, not an internet multiplayer test.
