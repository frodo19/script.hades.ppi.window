"""The remote of the Hades video analyser.

The analyser is no modal window: it gets the keys of the full screen video, and a keymap of that window that puts something else
on the arrows or on Back leaves it without them. This window has no controls and is modal, so it takes the keys while the
analyser is open (the service of the add-on opens it), and does what the analyser does with them itself:
left and right step through its views; up makes it larger, down smaller, and in its small size down moves it to the next corner;
OK paints it over the picture or not; Back closes it. The keys of the player (play, pause, stop) go on to the video.
The core has no builtin for the size, the corner and the paint, and it takes up / down / OK only while no modal window is open:
so for these keys this window closes, the action goes to the video window, and the window opens again.
"""
import json
import time

import xbmc
import xbmcaddon
import xbmcgui

HOME = 10000
OPEN = 'hades_ppi_window.keys'
LEFT, RIGHT, UP, DOWN = 1, 2, 3, 4
BACK = (9, 10, 92, 110)  # PARENT_DIR, PREVIOUS_MENU, NAV_BACK, MOUSE_RIGHT_CLICK
SELECT = (7, 100)
FORWARD = {12: 'PlayerControl(Play)', 13: 'PlayerControl(Stop)', 79: 'PlayerControl(Play)', 229: 'PlayerControl(Play)'}
# the stops of the analyser (CGUIDialogHadesScopes::Step()) and the builtins that choose them
STOPS = (('light', '', 'PlayerControl(HadesScopesLight)'), ('wave', 'rgb', 'PlayerControl(HadesScopesRGB)'),
         ('wave', 'apart', 'PlayerControl(HadesScopesParade)'), ('colours', '', 'PlayerControl(HadesScopesColours)'),
         ('film', '', 'PlayerControl(HadesScopesFilm)'), ('all', '', 'PlayerControl(HadesScopesAll)'),
         ('sound', '', 'PlayerControl(HadesScopesSound)'))
CORNER = 'videoplayer.hadesscopescorner'
LAST = 'videoplayer.hadesscopeslast'  # "view,size,paint"
SIZES = ('small', 'normal', 'large')
ROUND = {1: 2, 2: 4, 4: 3, 3: 1}  # top left, top right, bottom right, bottom left


def log(text):
    xbmc.log('script.hades.ppi.window: analyser keys: %s' % text, xbmc.LOGINFO)


def _visible():
    return xbmc.getCondVisibility('Window.IsVisible(hadesscopes)')


def _inroom():
    """In the room of the Sound view the core takes the arrows and OK itself (turn, tilt, next speaker), so this window must not be open."""
    return bool(_label('hades.scopes.sound.inroom'))


def _label(name):
    return xbmc.getInfoLabel('Window(hadesscopes).Property(%s)' % name)


def _diag(prev=[None]):
    """What the skin sees when it decides whether to slide the analyser down (to the log, when it changes)."""
    c = xbmc.getCondVisibility
    now = ('visible osd=%s seekbar=%s | osd=%s seekbar=%s hassub=%s subon=%s size=%s view=%s bottom=%s' % (
        c('Window.IsVisible(videoosd)'), c('Window.IsVisible(seekbar)'), c('Window.IsActive(videoosd)'), c('Window.IsActive(seekbar)'),
        c('VideoPlayer.HasSubtitles'),
        c('VideoPlayer.SubtitlesEnabled'), _label('hades.scopes.size'), _label('hades.scopes.view'),
        xbmcaddon.Addon('script.hades.ppi.window').getSetting('scopes_bottom')))
    if now != prev[0]:
        prev[0] = now
        log('skin sees: %s' % now)


def _rpc(method, **params):
    r = json.loads(xbmc.executeJSONRPC(json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params})))
    if 'error' in r:
        log('%s %s: %s' % (method, params, r['error']))
    return r.get('result', {})


class Keys(xbmcgui.WindowXMLDialog):
    def onInit(self):
        self.over = False
        self.busy = 0.0
        self.since = time.time()
        self.send = None
        self.form = ''
        self.pend = None
        self.at = 0  # the stop, where the analyser does not say
        import threading
        threading.Thread(target=self._watch, daemon=True).start()
        _diag()
        log('window open: view=%r mode=%r size=%r' % (_label('hades.scopes.view'), _label('hades.scopes.mode'), _label('hades.scopes.size')))

    def _watch(self):
        """It ends with the analyser, the video, or when the window of the add-on comes."""
        mon = xbmc.Monitor()
        while not mon.waitForAbort(0.25) and not self.over:
            _diag()
            if time.time() < self.busy:
                continue
            home = xbmcgui.Window(HOME)
            if (not _visible() and time.time() - self.since > 3) or not xbmc.getCondVisibility('Player.HasVideo') \
                    or home.getProperty('hades_ppi_window.open'):
                break
        if not self.over:
            self.over = True
            log('window closed (analyser visible: %s)' % _visible())
            self.close()

    def _stop(self):
        view, mode = _label('hades.scopes.view'), _label('hades.scopes.mode')
        for i, (v, m, _) in enumerate(STOPS):
            if v == view and (not m or m == mode or (m == 'rgb' and mode == 'luma')):
                self.at = i
                return i
        return self.at

    def _name(self):
        view, mode = _label('hades.scopes.view') or 'light', _label('hades.scopes.mode')
        return 'waveluma' if view == 'wave' and mode == 'luma' else 'waveapart' if view == 'wave' and mode == 'apart' else view

    def _press(self, by):
        """Left/right: on the waveform one press waits a moment, a second one the same way changes its form (together / side by side)."""
        import threading
        if _label('hades.scopes.size') == 'small' or _label('hades.scopes.view') != 'wave':
            self._step(by)
            return
        now = time.time()
        if self.pend and self.pend[0] == by and now - self.pend[1] < 0.5:
            self.pend = None
            self.form = 'rgb' if _label('hades.scopes.mode') == 'apart' else 'apart'
            self.busy = now + 1.0
            log('wave form: %s' % self.form)
            xbmc.executebuiltin('PlayerControl(HadesScopes%s)' % ('RGB' if self.form == 'rgb' else 'Parade'))
            return
        self.pend = (by, now)

        def later(mark=self.pend):
            if self.pend is mark and not self.over:
                self.pend = None
                self._step(by)
        threading.Timer(0.5, later).start()

    def _step(self, by):
        if _label('hades.scopes.size') == 'small':
            return  # in the corner the arrows are the video's, as in the analyser
        self.busy = time.time() + 1.0
        self.at = (self._stop() + by) % len(STOPS)
        log('view %d: %s' % (self.at, STOPS[self.at][2]))
        xbmc.executebuiltin(STOPS[self.at][2])

    def _again(self, size, corner, paint):
        """Close it, write what it keeps, open it: it reads the settings as it opens."""
        name = self._name()
        self.busy = time.time() + 4.0
        xbmc.executebuiltin('PlayerControl(HadesScopes)')
        for _ in range(15):
            xbmc.sleep(100)
            if not _visible():
                break
        _rpc('Settings.SetSettingValue', setting=LAST, value='%s,%s,%s' % (name, size, 'paint' if paint else 'clear'))
        if corner:
            _rpc('Settings.SetSettingValue', setting=CORNER, value=corner)
        xbmc.sleep(150)
        log('again: %s,%s,%s corner %s' % (name, size, 'paint' if paint else 'clear', corner))
        xbmc.executebuiltin('PlayerControl(HadesScopesOpen)')

    def _corner_now(self):
        try:
            return int(_rpc('Settings.GetSettingValue', setting=CORNER)['value'])
        except (KeyError, ValueError, TypeError):
            return 2

    def _send(self, name):
        """Up / down / OK are the analyser's own (size, corner, painting) and it takes them only when no modal window is open:
        this window closes, run() sends the action to the video window, then opens the window again."""
        log('to the video window: %s' % name)
        self.send = name
        self.over = True
        self.close()

    def _size(self, by):
        self._send('Up' if by > 0 else 'Down')

    def _paint(self):
        self._send('Select')

    def onAction(self, action):
        a = action.getId()
        log('action %s' % a)
        if _inroom() and _visible():
            # in the room the core takes the arrows, OK and Back itself, but only as actions (a keymap may give Up/Down other jobs) and
            # only when no modal window is open: this window passes each of them on and comes back
            name = {LEFT: 'Left', RIGHT: 'Right', UP: 'Up', DOWN: 'Down'}.get(a) or ('Select' if a in SELECT else 'Back' if a in BACK else '')
            if name:
                log('in the room: %s' % name)
                self.send = 'room:' + name
                self.over = True
                self.close()
                return
        if a in BACK:
            self.over = True
            if _visible():
                xbmc.executebuiltin('PlayerControl(HadesScopes)')
            self.close()
        elif a == LEFT:
            self._step(-1)
        elif a == RIGHT:
            self._step(1)
        elif a == UP:
            self._size(1)
        elif a == DOWN:
            self._size(-1)
        elif a in SELECT:
            self._paint()
        elif a in FORWARD:
            xbmc.executebuiltin(FORWARD[a])


def _name_all(keys):
    return keys._name() == 'all'


def run(path):
    home = xbmcgui.Window(HOME)
    try:
        while True:
            w = Keys('ScopesKeys.xml', path, 'Default', '1080i')
            w.doModal()
            send = w.send
            del w
            if not send:
                break
            room = send.startswith('room:')
            send = send[5:] if room else send
            xbmc.sleep(120 if room else 200)  # (the window is gone for the core only a moment after it returned)
            xbmc.executebuiltin('Action(%s,fullscreenvideo)' % send, True)
            xbmc.sleep(200 if room else 450)  # (the room opens a moment after its key)
            if not _visible() or not xbmc.getCondVisibility('Player.HasVideo') or home.getProperty('hades_ppi_window.open'):
                break
    finally:
        home.clearProperty(OPEN)
