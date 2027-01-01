# Hades PPI window

A Kodi add-on that opens the [LibreELEC Hades](https://github.com/hadesdevls/LibreELEC-Hades) player-information
panel as a window of its own, so it looks the same in every skin. The panel itself needs no Hades or skin file; the
optional [skin install](#skin-install) adds the video analyser look, the brightness graph and the fonts.

Version 3.1.0 follows LibreELEC Hades 3.1.0 (the add-on version is aligned to the Hades version).
Tested on LibreELEC Hades 3.1 (Kodi 22) with the skins Arctic Fuse 3, Estuary MOD V6 and an Arctic Zephyr Resurrection mod, and
on the stock Estuary (without the skin install, which a system skin does not allow).

<p>
  <img src="docs/overview.jpg" width="48%" alt="Overview page">
  <img src="docs/dolby-vision.jpg" width="48%" alt="Dolby Vision page">
</p>

## What it does

- Shows the Hades pages (video analyser, overview, video, Dolby Vision, sound, system, playback) with Hades' own values and texts. Left/Right on the tab bar wraps around.
- English and Hungarian texts: automatic by the language of Kodi, or chosen in the add-on settings (anything but Hungarian is shown in English). The English texts are the original Hades ones.
- Bind a key to `RunScript(script.hades.ppi.window)` (for example with Keymap Editor). The same key or Back closes it. Everything can be used with a remote control only.
- Rounded panel, adjustable colours and opacity, separate colours for the speaker circles and the height channels.
- Speakers: the layout comes from Hades; a legend tells which speakers get sound, which only render objects (receiver) and which are only declared. The four Atmos / DTS:X height channels (7.1.4 / 5.1.4 assumed) can be switched on in the settings.
- Restore button for changed picture settings, and the upscaler / Dolby Vision output lists, as in Hades. The "output of this video" row at the bottom is on every page.
- **Video analyser** tab (first tab, with a small "OK" hint while focused): opens the Hades video analyser. Its plate and frame follow the colours and outline of the panel and have their own settings (colour, opacity, frame, position at the bottom or the top).
- **Dolby Vision** tab: shown for a Dolby Vision film, or while Hades converts (HDR10 / HDR10+ ... to Dolby Vision). The page has the brightness graph of the film (where Hades makes it; see [Known limits](#known-limits)) and the average bitrate of the file next to the live bitrate.
- Optional per-core CPU load for skins, as the Home window properties `cb1.cores`, `cb1.coresc` and `cb1.cpu` (on by default, can be turned off in the settings).
- Optional web server for the TinyPPI Mobile app (off by default).

## Install

Download the add-on zip from [Releases](../../releases), then in Kodi: Add-ons > Install from zip file. Restart Kodi after an update.

## Skin install

Kodi takes the video analyser window, the player-information page of the Hades core and the fonts of an add-on window
**from the skin in use**, not from the add-on. To get the full look, the add-on puts a few files into that skin's
folder. Use the add-on settings > **Analyser in the skin** > put into the skin in use, then **restart Kodi**. Press it
again after an update of the add-on and in every skin you switch to.

| What is written | Why |
|---|---|
| `DialogHadesScopes.xml` | The analyser is a skin window. Without this file it has the Hades default look and the analyser settings do not apply. |
| `DialogHadesPlayerInfo.xml` (made empty) | The core draws the brightness graph only while its own player-info page is open. Emptying it lets the core draw the graph under this add-on's window. Without it the graph card of the Dolby Vision page does not appear. |
| `hppi-Inter-*.ttf` and `hppi_font*` entries in the skin's `Font.xml` | Kodi does not load the add-on's own fonts for its window, it resolves font names in the skin. Without them the window uses the skin's fonts, and the layout differs from skin to skin. |

A skin file that was there before is kept next to the new one as `*.hppi-backup`; **remove** in the same category restores it and takes the fonts and the `Font.xml` entries out. Keymap files are never touched.

**Before you turn the add-on off or uninstall it, press *remove* in the same category.** Kodi does not run any add-on code
then, so the files stay in the skin: the emptied `DialogHadesPlayerInfo.xml` makes the Hades player information blank and
`DialogHadesScopes.xml` leaves the video analyser empty in that skin until the files are removed by hand (or the add-on is
turned on and *remove* is pressed).

**Where it does not work:** the folder of a system skin is read-only, for example the stock Estuary of LibreELEC. The button
then shows a message and changes nothing. Skins you installed yourself work. Without the skin install the analyser has the
default Hades look, the graph card does not appear, and the main window uses the skin's own fonts (its layout can look
different from skin to skin). Nothing is broken or half-written.

## Known limits

- Needs Hades: the values come from the `hades.*` properties of its core.
- The brightness graph shows only the part already played for network (NFS/SMB) files, because that is how the core records it; for local files it reads ahead. HDR10 brightness is shown by the video analyser.
- While the window is open, the Kodi seek bar is closed when it appears on left/right.
- The key that opens the panel is not set by the add-on.

## Thanks

- **[LibreELEC Hades](https://github.com/hadesdevls/LibreELEC-Hades)** (hadesdevls): the player-information panel,
  its values and its texts are theirs; this add-on only shows them in a window of its own. Without Hades there would
  be nothing to show.
- **[TinyPPI Mobile](https://github.com/CE-Repo/tinyppi-mobile)** (jamal2367) and the TinyPPI add-on: the idea of a
  separate view of the player information, and the app the optional server is made for.
- **Kodi / Team Kodi** and the skin **Estuary**, from which the panel is derived.
- **[Inter](https://github.com/rsms/inter)** (The Inter Project Authors): the font of the window.

## Licence

GPL-2.0-only; see `LICENSE` and `NOTICE.md`.
