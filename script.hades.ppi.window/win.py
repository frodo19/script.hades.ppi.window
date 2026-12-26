import threading

import xbmc
import xbmcaddon
import xbmcgui
import hvars
import look

ACTION_PREVIOUS_MENU = 10
ACTION_NAV_BACK = 92
PROP = 'hades_ppi_window.open'
SHOW = 'hades_ppi_window.show'
CLOSE = 'hades_ppi_window.close'  # set by the buttons that open a list: the window goes first
STARTING = 'hades_ppi_window.starting'  # a press is opening the window already (a quick second press is ignored)
# The core of Hades publishes the hades.* properties only while a player information window is shown,
# or while this property of the Home window is 1 (meant for add-ons; the GPU readings are not part of it).
CHECK = 'hades.check.running'
REQUEST = 'hades.info.request.hades-ppi-window'  # Hades 3.0: asks the core for the details, renewed every second (it ends after 3 s)
API = 'hades.info.api'
# the keys that open the window close it too: O, and the key of the keymap files that is bound to it.
# The Down arrow is not here: it moves to the buttons below, and closes the window from the last one (see the template).
KEYS = (0xF04F, 0xF06F)

# The window takes the keys while it is shown; the ones the video would use are passed on.
FORWARD = {
    12: 'PlayerControl(Play)', 13: 'PlayerControl(Stop)',
    79: 'PlayerControl(Play)', 229: 'PlayerControl(Play)',
}

CURRENT = None
VARS = None
CORE = []  # the player information of the core is open under the window
_logged = 0


def _home():
    return xbmcgui.Window(10000)


class Win(xbmcgui.WindowXMLDialog):
    def onInit(self):
        _home().setProperty(PROP, 'true')

    def onAction(self, action):
        global _logged
        aid = action.getId()
        if _logged < 30:
            _logged += 1
            xbmc.log('script.hades.ppi.window: action %s, button %s' % (aid, hex(action.getButtonCode())), xbmc.LOGINFO)
        if aid in (ACTION_PREVIOUS_MENU, ACTION_NAV_BACK) or action.getButtonCode() in KEYS:
            self.close()
        elif aid in FORWARD:
            xbmc.executebuiltin(FORWARD[aid])
        else:
            super().onAction(action)


def close_current():
    if CURRENT is not None:
        try:
            CURRENT.close()
        except Exception:  # the window is already gone
            pass


def is_open():
    return bool(_home().getProperty(PROP))


def _aspect(home):
    # the row "Video aspect" is shown only when it differs from the displayed aspect ratio
    def num(label):
        try:
            return round(float(xbmc.getInfoLabel(label).replace(',', '.')), 2)
        except ValueError:
            return None
    a, b = num('Player.Process(videodar)'), num('VideoPlayer.VideoAspect')
    if b is not None and a != b:
        home.setProperty('hppi.aspdiff', '1')
    else:
        home.clearProperty('hppi.aspdiff')


def _heights():
    # 0 (off), 2 or 4 height channels; the old on/off setting ('true') meant four
    v = xbmcaddon.Addon(look.ID).getSetting('atmos_heights')
    return {'2': 2, '4': 4, 'true': 4}.get(v, 0)


def _speakers(home):
    # hppi.spk is hades.audio.spk; for Atmos / DTS:X (objects, passthrough) the height channels are added, if the setting says so:
    # two (7.1.2 / 5.1.2: the front pair) or four (7.1.4 / 5.1.4)
    spk = home.getProperty('hades.audio.spk')
    codec = xbmc.getInfoLabel('VideoPlayer.AudioCodec')
    n = _heights()
    if spk and n and (codec in ('truehd_atmos', 'eac3_ddp_atmos') or codec.startswith('dtshd_ma_x')):
        for ch in ('TFL', 'TFR', 'TBL', 'TBR')[:n]:
            if ';%s;' % ch not in spk:
                spk = spk.rstrip(';') + ';%s;' % ch
    if spk:
        home.setProperty('hppi.spk', spk)
    else:
        home.clearProperty('hppi.spk')


def _watch(w):
    # the window goes when the video ends
    mon = xbmc.Monitor()
    n = 0
    while not mon.waitForAbort(0.03):
        if CURRENT is not w:
            return
        n += 1
        if xbmc.getCondVisibility('Window.IsActive(seekbar)'):
            # the core opens it on left/right: it only goes away, nothing is seeked
            xbmc.executebuiltin('Dialog.Close(seekbar,true)')
        if n % 16 == 0 and VARS is not None:
            VARS.publish(_home())  # the variables of the window, twice a second
            _aspect(_home())
            _speakers(_home())
        if _home().getProperty(CLOSE):
            close_current()
            return
        if not xbmc.getCondVisibility('Player.HasVideo'):
            close_current()
            return


def _gpu():
    # AMD (amdgpu): the load and the temperature from sysfs; the core of Hades gives them only to its own windows
    import glob
    load = temp = ''
    try:
        for f in glob.glob('/sys/class/drm/card*/device/gpu_busy_percent'):
            load = open(f).read().strip()
            break
        for f in glob.glob('/sys/class/drm/card*/device/hwmon/hwmon*/temp1_input'):
            temp = str(int(open(f).read().strip()) // 1000) + '\u00b0C'
            break
    except Exception:
        pass
    return load, temp


def _read(path):
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return ''


def _cpu_mhz():
    # the average clock of the cores, from cpufreq
    import glob
    v = []
    for f in glob.glob('/sys/devices/system/cpu/cpu[0-9]*/cpufreq/scaling_cur_freq'):
        t = _read(f)
        if t.isdigit():
            v.append(int(t) // 1000)
    return str(round(sum(v) / len(v))) if v else ''


def _gpu_mhz():
    # AMD: the shader clock (hwmon freq1_input, in Hz, or the starred line of pp_dpm_sclk); Intel: gt_cur_freq_mhz
    import glob
    import re
    for f in glob.glob('/sys/class/drm/card*/device/hwmon/hwmon*/freq1_input'):
        t = _read(f)
        if t.isdigit():
            return str(int(t) // 1000000)
    for f in glob.glob('/sys/class/drm/card*/device/pp_dpm_sclk'):
        m = re.search(r'(\d+)\s*[Mm][Hh][Zz]\s*\*', _read(f))
        if m:
            return m.group(1)
    for f in glob.glob('/sys/class/drm/card*/gt_cur_freq_mhz') + glob.glob('/sys/class/drm/card*/gt/gt0/rps_cur_freq_mhz'):
        t = _read(f)
        if t.isdigit():
            return t
    return ''


def _ram_used(home):
    # "1918 / 7574" -> "1918"
    t = home.getProperty('hades.sys.memory')
    return t.split('/')[0].strip() if t else ''


# English phrases the core puts into hades.pic.changed that it leaves untranslated (Hungarian only)
PIC_HU = (
    ('fényesebb a standard Dolby Visionben', 'fényesebb, mint a standard Dolby Vision'),
    ('világosabb szabványos Dolby Visionben', 'fényesebb, mint a standard Dolby Vision'),
    ('brighter in standard Dolby Vision', 'fényesebb, mint a standard Dolby Vision'),
    ('brighter than mastered', 'fényesebb a masterelt képnél'),
    ('highlight detail added', 'csúcsfény-részletek hozzáadva'),
    ('brightness changed', 'a fényesség megváltozott'),
    ('specks left out', 'pontok kihagyva'),
    ('black lifted', 'fekete emelve'),
    ('no trims in the mapping', 'nincsenek trimek a leképezésben'),
)


def _pic_changed(text, hu):
    if hu:
        for en, h in PIC_HU:
            text = text.replace(en, h)
    return text


EXTRA = ('hppi.cpumhz', 'hppi.gpumhz', 'hppi.ramused')


def _gpu_loop(w):
    mon = xbmc.Monitor()
    home = _home()
    hu = look.language() == 'hu'
    while True:
        if CURRENT is not w:
            return
        if home.getProperty(API) == '1':
            home.setProperty(REQUEST, '1')
        home.setProperty('hppi.pic.changed', _pic_changed(home.getProperty('hades.pic.changed'), hu))
        load, temp = _gpu()
        if load or temp:
            home.setProperty('hades.sys.gpuread', '1')
            home.setProperty('hades.sys.gpu', load)
            home.setProperty('hades.sys.gputemp', temp)
        for name, val in zip(EXTRA, (_cpu_mhz(), _gpu_mhz(), _ram_used(home))):
            if val:
                home.setProperty(name, val)
            else:
                home.clearProperty(name)
        if mon.waitForAbort(1.0):
            return


def show(path):
    global VARS
    """Open the window and keep it until it is closed (blocks)."""
    global CURRENT
    if is_open():
        close_current()
        return
    if _home().getProperty(STARTING):
        return
    _home().setProperty(STARTING, 'true')
    xbmc.log('script.hades.ppi.window: window opened', xbmc.LOGINFO)
    w = None
    try:
        look.generate(path)
        try:
            import skinfile
            if skinfile.panel_hidden() and xbmc.getCondVisibility('Player.HasVideo'):
                if not xbmc.getCondVisibility('Window.IsVisible(hadesplayerinfo)'):
                    xbmc.executebuiltin('ActivateWindow(hadesplayerinfo)')
                    for _ in range(20):
                        if xbmc.getCondVisibility('Window.IsVisible(hadesplayerinfo)'):
                            break
                        xbmc.sleep(100)
                CORE.append(1)
        except Exception as e:
            xbmc.log('script.hades.ppi.window: core panel: %r' % (e,), xbmc.LOGWARNING)
        VARS = hvars.Vars(look.includes_file(path))
        _home().setProperty(CHECK, '1')
        if _home().getProperty(API) == '1':
            _home().setProperty(REQUEST, '1')
        xbmc.sleep(500)  # the core publishes its values; then the variables are worked out from them
        VARS.publish(_home())
        _aspect(_home())
        _speakers(_home())
        w = Win('PlayerInfo.xml', path, 'Default', '1080i')
        CURRENT = w
        _home().setProperty(CHECK, '1')
        _home().setProperty(SHOW, 'true')
        threading.Thread(target=_watch, args=(w,), daemon=True).start()
        threading.Thread(target=_gpu_loop, args=(w,), daemon=True).start()
        w.doModal()
    finally:
        CURRENT = None
        if CORE:
            del CORE[:]
            xbmc.executebuiltin('Dialog.Close(hadesplayerinfo,true)')
        if VARS is not None:
            VARS.clear(_home())
        for name in (PROP, SHOW, CHECK, REQUEST, STARTING, CLOSE, 'hades.sys.gpuread', 'hades.sys.gpu', 'hades.sys.gputemp', 'hppi.aspdiff', 'hppi.spk') + EXTRA:
            _home().clearProperty(name)
        del w
