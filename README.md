# script.hades.ppi.window

Hades player information as a self-contained **Kodi add-on window**, for the LibreELEC **Hades** build (Kodi 22).

The add-on shows the Hades player info (video, Dolby Vision, audio, system, playback) as its own window, in place of the Hades pages. It brings its own textures, strings and fonts, so the main window looks the same in every skin. It also provides the look of the Hades **video analyser** and a "brightness of the film" graph card for Dolby Vision.

Everything works with a **remote control only**: no keyboard is needed for any step below.

## Requirements

- LibreELEC with the Hades build (Kodi 22)
- A skin you installed yourself, if you want the analyser look and the same fonts in the main window (see [Skin install](#skin-install))

## Install

1. Download `script.hades.ppi.window-<version>.zip` from the [Releases](../../releases) page.
2. Kodi: Add-ons → Install from zip file.
3. Restart Kodi.

## Use

- The window opens from the player information of Hades during playback.
- Pages (tab bar): **Video analyser**, **Overview**, **Video**, **Dolby Vision**, **Audio**, **System**, **Playback**. Left/Right moves between the tabs and wraps around. A small "OK" hint shows next to the focused Video analyser tab.
- The **Dolby Vision** tab is shown for a Dolby Vision film, or while Hades converts (HDR10 / HDR10+ ... to Dolby Vision).
- The row at the bottom ("Output of this video") selects the Dolby Vision output; it is available on every page.

## Settings

| Category | What it holds |
|---|---|
| Backgrounds | Colours and transparency of the panel and of the analyser plate and frame |
| Text colours | Colours of the texts |
| Advanced | Further options |
| Mobile app | TinyPPI Mobile compatible interface |
| **Analyser in the skin** | The two buttons that put the analyser look and the fonts into the skin in use, or remove them |

## Skin install

Kodi takes the **video analyser window**, the **core player-info page** and the **fonts** of an add-on window from the **skin in use**, not from the add-on. So the add-on has to put a few files into the skin's folder. Use *Analyser in the skin → put into the skin in use* (and restart Kodi afterwards):

| What | Why |
|---|---|
| `DialogHadesScopes.xml` | The analyser window is a skin window. Without it the analyser has the Hades default look and the colour/layout settings do not apply. |
| `DialogHadesPlayerInfo.xml` (made empty) | The core draws the brightness graph only while its own player-info page is open. Emptying it lets the core draw the graph under this add-on's window. Without it the graph card of the Dolby Vision page does not appear. |
| `hppi-Inter-*.ttf` and `hppi_font*` entries in `Font.xml` | Kodi does not load the add-on's own fonts for its window. Without them the window uses the skin's fonts, and the layout differs from skin to skin. |

A skin file that was there before is saved as `*.hppi-backup`. *Remove* restores it and takes the fonts and the `Font.xml` entries out. Keymap files are never touched. Press the button again after updating the add-on and in every skin you switch to.

### Skins where it does not work

The folder of a **system skin is read-only**, for example the stock **Estuary** of LibreELEC. The button then shows a message and **changes nothing**. Skins you installed yourself (Arctic Fuse 3, Estuary MOD, Zephyr mods and so on) work.

If the add-on cannot write into the skin: the analyser has the default Hades look, the brightness graph card does not appear, and the main window uses the skin's own fonts, so its layout can look different. Nothing is broken or half-written.

## Notes

- The brightness graph shows only the part already played for network (NFS/SMB) files, because that is how the core records it. For local files it reads ahead.
- HDR10 brightness is shown by the video analyser, not by the graph card.

## License

GPL-2.0-only. The bundled Inter fonts are under the SIL Open Font License 1.1.
