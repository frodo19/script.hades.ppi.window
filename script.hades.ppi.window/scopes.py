"""Remote control for the Hades video analyser: OK steps through its views, Back closes it."""
import threading

import xbmc
import xbmcgui

STEPS = 4  # PlayerControl(HadesScopes): waveform, RGB, RGB parade, then it closes
OPEN = 'PlayerControl(HadesScopes)'
SELECT = (7, 100)  # ACTION_SELECT_ITEM, ACTION_MOUSE_LEFT_CLICK
BACK = (9, 10, 92, 110)  # PARENT_DIR, PREVIOUS_MENU, NAV_BACK, MOUSE_RIGHT_CLICK


class Keys(xbmcgui.WindowXMLDialog):
    def onInit(self):
        self.step = 1
        self.over = False
        xbmc.executebuiltin(OPEN)
        threading.Thread(target=self._watch, daemon=True).start()

    def _watch(self):
        """The video ended or Kodi is quitting: nothing to hold the keys for."""
        mon = xbmc.Monitor()
        while not mon.waitForAbort(1.0) and not self.over:
            if not xbmc.getCondVisibility('Player.HasVideo'):
                break
        if not self.over:
            self.close()

    def _press(self):
        xbmc.executebuiltin(OPEN)
        self.step += 1

    def onAction(self, action):
        a = action.getId()
        if a in SELECT:
            self._press()
            if self.step >= STEPS:  # the press that closed the analyser
                self.over = True
                self.close()
        elif a in BACK:
            while self.step < STEPS:  # the remaining presses close it
                self._press()
                xbmc.sleep(150)
            self.over = True
            self.close()


def run(path):
    w = Keys('ScopesKeys.xml', path, 'Default', '1080i')
    w.doModal()
    del w
