# Hades PPI window

A Kodi add-on that opens the [LibreELEC Hades](https://github.com/hadesdevls/LibreELEC-Hades) player-information
panel as a window of its own, so it looks the same in every skin and does not replace any Hades or skin file.

Tested on LibreELEC Hades 1.3 (Kodi 22) with the skin Arctic Fuse 3; not tested elsewhere.

<p>
  <img src="docs/overview.jpg" width="48%" alt="Overview page">
  <img src="docs/dolby-vision.jpg" width="48%" alt="Dolby Vision page">
</p>

## What it does

- Shows the Hades pages (overview, video, Dolby Vision, sound, system) with Hades' own values and texts.
- English and Hungarian texts: automatic by the language of Kodi, or chosen in the add-on settings (anything but Hungarian is shown in English). The English texts are the original Hades ones.
- Bind a key to `RunScript(script.hades.ppi.window)` (for example with Keymap Editor). The same key or Back closes it.
- Rounded panel, adjustable colours and opacity, separate colours for the speaker circles and the height channels.
- Speakers: the layout comes from Hades; a legend tells which speakers get sound, which only render objects (receiver) and which are only declared. The four Atmos / DTS:X height channels (7.1.4 / 5.1.4 assumed) can be switched on in the settings.
- Restore button for changed picture settings, and the upscaler / Dolby Vision output lists, as in Hades.
- Dolby Vision page: the brightness graph of the film (where Hades makes it; the panel grows to make room), and the average bitrate of the file next to the live bitrate.
- Optional per-core CPU load for skins, as the Home window properties `cb1.cores`, `cb1.coresc` and `cb1.cpu` (on by default, can be turned off in the settings).
- Optional web server for the TinyPPI Mobile app (off by default).

## Install

Download the add-on zip, then in Kodi: Add-ons > Install from zip file. Restart Kodi after an update.

## Known limits

- Needs Hades: the values come from the `hades.*` properties of its core.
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
