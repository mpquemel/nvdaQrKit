"""Headless NVDA + wxPython runtime stubs and strict offline block_network fixture for pytest."""

from __future__ import annotations

import builtins
import logging
import socket
import sys
import tempfile
import types
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
ADDON_DIR = REPO_ROOT / "addon"
VENV_DEPS = REPO_ROOT / ".venv_deps"

for p in (str(ADDON_DIR), str(VENV_DEPS)):
    if p not in sys.path:
        sys.path.insert(0, p)

# Install gettext fallback _() into builtins for headless testing
if not hasattr(builtins, "_"):
    builtins._ = lambda s: s  # type: ignore[attr-defined]


def _install_nvda_stubs() -> None:
    """Install lightweight NVDA and wxPython stubs so GlobalPlugin and UI run headlessly in pytest."""
    # 1. logHandler
    log_mod = types.ModuleType("logHandler")
    log_mod.log = logging.getLogger("nvdaQrKit.test")  # type: ignore[attr-defined]
    sys.modules.setdefault("logHandler", log_mod)

    # 2. globalVars
    gv_mod = types.ModuleType("globalVars")
    default_cfg_dir = tempfile.mkdtemp(prefix="nvdaQrKit_test_cfg_")
    gv_mod.appArgs = types.SimpleNamespace(configPath=default_cfg_dir, secure=False)  # type: ignore[attr-defined]
    sys.modules.setdefault("globalVars", gv_mod)

    # 3. NVDAState
    state_mod = types.ModuleType("NVDAState")
    state_mod._allow_disk = True  # type: ignore[attr-defined]
    state_mod.shouldWriteToDisk = lambda: state_mod._allow_disk  # type: ignore[attr-defined]
    sys.modules.setdefault("NVDAState", state_mod)

    # 4. utils.security
    utils_mod = types.ModuleType("utils")
    sec_mod = types.ModuleType("utils.security")
    sec_mod._secure_desktop = False  # type: ignore[attr-defined]
    sec_mod.isRunningOnSecureDesktop = lambda: sec_mod._secure_desktop  # type: ignore[attr-defined]
    utils_mod.security = sec_mod  # type: ignore[attr-defined]
    sys.modules.setdefault("utils", utils_mod)
    sys.modules.setdefault("utils.security", sec_mod)

    # 5. config (dict-like conf, spec, profiles[0], and configSections)
    class _ConfDict(dict):
        def __init__(self) -> None:
            super().__init__()
            self.spec: Dict[str, Any] = {}
            self.profiles: List[Dict[str, Any]] = [{}]

        def save(self) -> None:
            pass

    class _ConfigSections:
        def __init__(self) -> None:
            self.registered: Dict[str, Dict[str, Any]] = {}

        def registerSection(self, name: str, spec: Dict[str, Any], isBaseOnly: bool = False) -> None:
            self.registered[name] = {"spec": dict(spec), "isBaseOnly": isBaseOnly}

        def unregisterSection(self, name: str) -> None:
            self.registered.pop(name, None)

    cfg_mod = types.ModuleType("config")
    cfg_mod.conf = _ConfDict()  # type: ignore[attr-defined]
    cfg_mod.configSections = _ConfigSections()  # type: ignore[attr-defined]
    sys.modules.setdefault("config", cfg_mod)

    # 6. addonHandler
    ah_mod = types.ModuleType("addonHandler")
    ah_mod.initTranslation = lambda: None  # type: ignore[attr-defined]
    sys.modules.setdefault("addonHandler", ah_mod)

    # 7. api & textInfos & languageHandler
    api_mod = types.ModuleType("api")
    api_mod._focus_obj = None  # type: ignore[attr-defined]
    api_mod._nav_obj = None  # type: ignore[attr-defined]
    api_mod.getFocusObject = lambda: api_mod._focus_obj  # type: ignore[attr-defined]
    api_mod.getNavigatorObject = lambda: api_mod._nav_obj  # type: ignore[attr-defined]
    sys.modules.setdefault("api", api_mod)

    ti_mod = types.ModuleType("textInfos")
    ti_mod.POSITION_SELECTION = "selection"  # type: ignore[attr-defined]
    sys.modules.setdefault("textInfos", ti_mod)

    lh_mod = types.ModuleType("languageHandler")
    lh_mod.getLanguage = lambda: "en"  # type: ignore[attr-defined]
    sys.modules.setdefault("languageHandler", lh_mod)

    # 8. globalPluginHandler
    gph_mod = types.ModuleType("globalPluginHandler")

    class _GlobalPlugin:
        def __init__(self, *args, **kwargs) -> None:
            self._dynamic_gestures: Dict[str, str] = {}

        def bindGesture(self, gesture_id: str, script_name: str) -> None:
            self._dynamic_gestures[gesture_id] = script_name

        def removeGestureBinding(self, gesture_id: str) -> None:
            self._dynamic_gestures.pop(gesture_id, None)

        def clearGestureBindings(self) -> None:
            self._dynamic_gestures.clear()

        def terminate(self) -> None:
            pass

    gph_mod.GlobalPlugin = _GlobalPlugin  # type: ignore[attr-defined]
    sys.modules.setdefault("globalPluginHandler", gph_mod)

    # 9. scriptHandler
    sh_mod = types.ModuleType("scriptHandler")

    def _script(
        description: str = "",
        category: str | None = None,
        gesture: str | None = None,
        gestures: list[str] | None = None,
        **kwargs,
    ):
        def _decorator(func):
            func.__doc__ = description
            func.category = category
            all_g: List[str] = []
            if gesture:
                all_g.append(gesture)
            if gestures:
                all_g.extend(gestures)
            func.gestures = all_g
            return func

        return _decorator

    sh_mod.script = _script  # type: ignore[attr-defined]
    sys.modules.setdefault("scriptHandler", sh_mod)

    # 10. ui & tones
    ui_mod = types.ModuleType("ui")
    ui_mod.messages = []  # type: ignore[attr-defined]
    ui_mod.message = lambda text: ui_mod.messages.append(text)  # type: ignore[attr-defined]
    sys.modules.setdefault("ui", ui_mod)

    tones_mod = types.ModuleType("tones")
    tones_mod.beeps = []  # type: ignore[attr-defined]
    tones_mod.beep = lambda hz, length: tones_mod.beeps.append((hz, length))  # type: ignore[attr-defined]
    sys.modules.setdefault("tones", tones_mod)

    # 11. Rich wx stub tracking created controls, labels, focus, and default button for a11y tests!
    wx_mod = types.ModuleType("wx")

    class _EvtHandler:
        def __init__(self) -> None:
            self._bindings: List[Any] = []

        def Bind(self, event, handler, source=None, id=None) -> None:
            self._bindings.append((event, handler, source, id))

        def Unbind(self, event, source=None, id=None, handler=None) -> bool:
            self._bindings = [b for b in self._bindings if b[0] != event]
            return True

    class _Window(_EvtHandler):
        def __init__(self, parent=None, id=-1, label: str = "", value: str = "", **kwargs) -> None:
            super().__init__()
            self._parent = parent
            self._id = id
            self._label = label
            self._name = ""
            self._value: Any = value
            self._enabled = True
            self._shown = True
            self._focused = False
            self._children: List[_Window] = []
            self._drop_target = None
            if parent is not None and hasattr(parent, "_children"):
                parent._children.append(self)

        def AcceptsFocus(self) -> bool:
            return True

        def AcceptsFocusFromKeyboard(self) -> bool:
            return True

        def SetLabel(self, lbl: str) -> None:
            self._label = lbl

        def GetLabel(self) -> str:
            return self._label

        def SetName(self, name: str) -> None:
            self._name = name

        def GetName(self) -> str:
            return self._name

        def SetValue(self, val: Any) -> None:
            self._value = val

        def GetValue(self) -> Any:
            return self._value

        def Enable(self, flag: bool = True) -> None:
            self._enabled = bool(flag)

        def IsEnabled(self) -> bool:
            return self._enabled

        def Show(self, flag: bool = True) -> None:
            self._shown = bool(flag)

        def Hide(self) -> None:
            self._shown = False

        def IsShown(self) -> bool:
            return self._shown

        def SetFocus(self) -> None:
            self._focused = True

        def FindFocus(self):
            return self

        def SetDropTarget(self, target) -> None:
            self._drop_target = target

        def SetSizer(self, sizer) -> None:
            self._sizer = sizer

        def SetSizerAndFit(self, sizer) -> None:
            self._sizer = sizer

        def SetMinSize(self, sz) -> None:
            pass

        def Layout(self) -> None:
            pass

        def Fit(self) -> None:
            pass

        def Raise(self) -> None:
            pass

        def Close(self) -> None:
            self._shown = False
            for ev, handler, _, _ in list(self._bindings):
                if ev == wx_mod.EVT_CLOSE:
                    handler(types.SimpleNamespace(Skip=lambda: None))

        def Destroy(self) -> None:
            self._shown = False

    class _Panel(_Window):
        pass

    class _Dialog(_Window):
        def __init__(self, parent=None, title: str = "", **kwargs) -> None:
            super().__init__(parent=parent, label=title, **kwargs)
            self._title = title
            self._default_btn: Optional[_Button] = None
            self._escape_id: Optional[int] = None

        def GetTitle(self) -> str:
            return self._title

        def SetEscapeId(self, eid: int) -> None:
            self._escape_id = eid

        def CentreOnScreen(self) -> None:
            pass

        def CenterOnScreen(self) -> None:
            pass

        def ShowModal(self) -> int:
            return wx_mod.ID_OK

    class _StaticText(_Window):
        def AcceptsFocus(self) -> bool:
            return False

    class _StaticBitmap(_Window):
        def SetBitmap(self, bmp) -> None:
            self._bmp = bmp

    class _Button(_Window):
        def SetDefault(self) -> None:
            p = self._parent
            while p is not None and not isinstance(p, _Dialog):
                p = getattr(p, "_parent", None)
            if p is not None:
                p._default_btn = self

    class _TextCtrl(_Window):
        pass

    class _CheckBox(_Window):
        def __init__(self, parent=None, id=-1, label: str = "", **kwargs) -> None:
            super().__init__(parent=parent, id=id, label=label, value=False, **kwargs)

    class _Choice(_Window):
        def __init__(self, parent=None, id=-1, choices: Optional[List[str]] = None, **kwargs) -> None:
            super().__init__(parent=parent, id=id, **kwargs)
            self._choices = list(choices or [])
            self._sel = 0

        def SetItems(self, items: List[str]) -> None:
            self._choices = list(items)

        def SetSelection(self, idx: int) -> None:
            self._sel = idx

        def GetSelection(self) -> int:
            return self._sel

        def GetStringSelection(self) -> str:
            if 0 <= self._sel < len(self._choices):
                return self._choices[self._sel]
            return ""

    class _SpinCtrl(_Window):
        def __init__(self, parent=None, id=-1, min: int = 0, max: int = 100, initial: int = 0, **kwargs) -> None:
            super().__init__(parent=parent, id=id, value=initial, **kwargs)
            self._min = min
            self._max = max

    class _ListCtrl(_Window):
        def __init__(self, parent=None, id=-1, **kwargs) -> None:
            super().__init__(parent=parent, id=id, **kwargs)
            self._columns: List[str] = []
            self._rows: List[List[str]] = []
            self._selected = -1

        def InsertColumn(self, idx: int, title: str, width: int = 100) -> None:
            self._columns.append(title)

        def InsertItem(self, idx: int, text: str) -> int:
            self._rows.insert(idx, [text] + [""] * max(0, len(self._columns) - 1))
            return idx

        def SetItem(self, row: int, col: int, text: str) -> None:
            while len(self._rows[row]) <= col:
                self._rows[row].append("")
            self._rows[row][col] = text

        def DeleteAllItems(self) -> None:
            self._rows.clear()
            self._selected = -1

        def Select(self, idx: int) -> None:
            self._selected = idx

        def GetFirstSelected(self) -> int:
            return self._selected

    class _BoxSizer:
        def __init__(self, orient=0) -> None:
            self.items: List[Any] = []

        def Add(self, item, *args, **kwargs) -> None:
            self.items.append(item)

        def Clear(self, delete_windows: bool = False) -> None:
            self.items.clear()

    class _FileDropTarget:
        def __init__(self) -> None:
            pass

    class _Clipboard:
        def __init__(self) -> None:
            self._opened = False
            self._text: Optional[str] = None
            self._bitmap: Optional[Any] = None
            self._files: Optional[List[str]] = None

        def Open(self) -> bool:
            self._opened = True
            return True

        def Close(self) -> None:
            self._opened = False

        def Flush(self) -> bool:
            return True

        def Clear(self) -> None:
            self._text = None
            self._bitmap = None
            self._files = None

        def IsSupported(self, fmt) -> bool:
            code = getattr(fmt, "code", fmt)
            if code == wx_mod.DF_UNICODETEXT:
                return self._text is not None
            if code in (wx_mod.DF_BITMAP, wx_mod.DF_DIB):
                return self._bitmap is not None
            if code == wx_mod.DF_FILENAME:
                return bool(self._files)
            return False

        def SetData(self, obj) -> bool:
            if isinstance(obj, _TextDataObject):
                self._text = obj.GetText()
                return True
            if isinstance(obj, _BitmapDataObject):
                self._bitmap = obj.GetBitmap()
                return True
            return False

        def GetData(self, obj) -> bool:
            if isinstance(obj, _TextDataObject) and self._text is not None:
                obj._text = self._text
                return True
            if isinstance(obj, _FileDataObject) and self._files:
                obj._files = list(self._files)
                return True
            if isinstance(obj, _BitmapDataObject) and self._bitmap is not None:
                obj._bmp = self._bitmap
                return True
            return False

    class _DataFormat:
        def __init__(self, code: int) -> None:
            self.code = code

    class _TextDataObject:
        def __init__(self, text: str = "") -> None:
            self._text = text

        def GetText(self) -> str:
            return self._text

    class _FileDataObject:
        def __init__(self) -> None:
            self._files: List[str] = []

        def GetFilenames(self) -> List[str]:
            return list(self._files)

    class _Image:
        def __init__(self, stream=None, img_type=0) -> None:
            self._bytes = stream.read() if stream is not None and hasattr(stream, "read") else b""

        def IsOk(self) -> bool:
            return bool(self._bytes)

        def Scale(self, w: int, h: int, quality: int = 0):
            return self

        def SaveFile(self, stream, img_type=0) -> bool:
            stream.write(self._bytes)
            return True

    class _Bitmap:
        def __init__(self, img=None) -> None:
            self._img = img

        def IsOk(self) -> bool:
            return self._img is not None

        def ConvertToImage(self):
            return self._img

    class _BitmapDataObject:
        def __init__(self, bmp=None) -> None:
            self._bmp = bmp

        def GetBitmap(self):
            return self._bmp

    class _MenuItem:
        _counter = 100

        def __init__(self, item_id: int, label: str) -> None:
            self._id = item_id if item_id > 0 else self._next_id()
            self.label = label

        @classmethod
        def _next_id(cls) -> int:
            cls._counter += 1
            return cls._counter

        def GetId(self) -> int:
            return self._id

    class _Menu:
        def __init__(self) -> None:
            self.items: List[_MenuItem] = []

        def Append(self, item_id: int, label: str) -> _MenuItem:
            mi = _MenuItem(item_id, label)
            self.items.append(mi)
            return mi

        def Remove(self, item: _MenuItem) -> None:
            if item in self.items:
                self.items.remove(item)

    wx_mod.EvtHandler = _EvtHandler  # type: ignore[attr-defined]
    wx_mod.Window = _Window  # type: ignore[attr-defined]
    wx_mod.Panel = _Panel  # type: ignore[attr-defined]
    wx_mod.Dialog = _Dialog  # type: ignore[attr-defined]
    wx_mod.StaticText = _StaticText  # type: ignore[attr-defined]
    wx_mod.StaticBitmap = _StaticBitmap  # type: ignore[attr-defined]
    wx_mod.Button = _Button  # type: ignore[attr-defined]
    wx_mod.TextCtrl = _TextCtrl  # type: ignore[attr-defined]
    wx_mod.CheckBox = _CheckBox  # type: ignore[attr-defined]
    wx_mod.Choice = _Choice  # type: ignore[attr-defined]
    wx_mod.SpinCtrl = _SpinCtrl  # type: ignore[attr-defined]
    wx_mod.ListCtrl = _ListCtrl  # type: ignore[attr-defined]
    wx_mod.BoxSizer = _BoxSizer  # type: ignore[attr-defined]
    wx_mod.Sizer = _BoxSizer  # type: ignore[attr-defined]
    wx_mod.FileDropTarget = _FileDropTarget  # type: ignore[attr-defined]
    wx_mod.TheClipboard = _Clipboard()  # type: ignore[attr-defined]
    wx_mod.DataFormat = _DataFormat  # type: ignore[attr-defined]
    wx_mod.TextDataObject = _TextDataObject  # type: ignore[attr-defined]
    wx_mod.FileDataObject = _FileDataObject  # type: ignore[attr-defined]
    wx_mod.BitmapDataObject = _BitmapDataObject  # type: ignore[attr-defined]
    wx_mod.Image = _Image  # type: ignore[attr-defined]
    wx_mod.Bitmap = _Bitmap  # type: ignore[attr-defined]
    wx_mod.Menu = _Menu  # type: ignore[attr-defined]
    wx_mod.MenuItem = _MenuItem  # type: ignore[attr-defined]
    wx_mod.CommandEvent = object  # type: ignore[attr-defined]
    wx_mod.KeyEvent = object  # type: ignore[attr-defined]
    wx_mod.CloseEvent = object  # type: ignore[attr-defined]
    wx_mod.ListEvent = object  # type: ignore[attr-defined]
    wx_mod.FileDialog = _Dialog  # type: ignore[attr-defined]
    wx_mod.DirDialog = _Dialog  # type: ignore[attr-defined]
    wx_mod.TextEntryDialog = _Dialog  # type: ignore[attr-defined]
    wx_mod.SingleChoiceDialog = _Dialog  # type: ignore[attr-defined]
    wx_mod.EVT_MENU = "EVT_MENU"  # type: ignore[attr-defined]
    wx_mod.EVT_BUTTON = "EVT_BUTTON"  # type: ignore[attr-defined]
    wx_mod.EVT_CHOICE = "EVT_CHOICE"  # type: ignore[attr-defined]
    wx_mod.EVT_TEXT = "EVT_TEXT"  # type: ignore[attr-defined]
    wx_mod.EVT_CHECKBOX = "EVT_CHECKBOX"  # type: ignore[attr-defined]
    wx_mod.EVT_CHAR_HOOK = "EVT_CHAR_HOOK"  # type: ignore[attr-defined]
    wx_mod.EVT_CLOSE = "EVT_CLOSE"  # type: ignore[attr-defined]
    wx_mod.EVT_LIST_ITEM_SELECTED = "EVT_LIST_ITEM_SELECTED"  # type: ignore[attr-defined]
    wx_mod.ID_ANY = -1  # type: ignore[attr-defined]
    wx_mod.ID_OK = 5100  # type: ignore[attr-defined]
    wx_mod.ID_CANCEL = 5101  # type: ignore[attr-defined]
    wx_mod.VERTICAL = 8  # type: ignore[attr-defined]
    wx_mod.HORIZONTAL = 4  # type: ignore[attr-defined]
    wx_mod.EXPAND = 8192  # type: ignore[attr-defined]
    wx_mod.ALL = 240  # type: ignore[attr-defined]
    wx_mod.RIGHT = 32  # type: ignore[attr-defined]
    wx_mod.TOP = 16  # type: ignore[attr-defined]
    wx_mod.ALIGN_CENTER_VERTICAL = 2048  # type: ignore[attr-defined]
    wx_mod.DEFAULT_DIALOG_STYLE = 1  # type: ignore[attr-defined]
    wx_mod.RESIZE_BORDER = 2  # type: ignore[attr-defined]
    wx_mod.TE_MULTILINE = 32  # type: ignore[attr-defined]
    wx_mod.TE_READONLY = 16  # type: ignore[attr-defined]
    wx_mod.TE_PASSWORD = 2048  # type: ignore[attr-defined]
    wx_mod.LC_REPORT = 32  # type: ignore[attr-defined]
    wx_mod.LC_SINGLE_SEL = 8192  # type: ignore[attr-defined]
    wx_mod.BORDER_SUNKEN = 32768  # type: ignore[attr-defined]
    wx_mod.DF_UNICODETEXT = 13  # type: ignore[attr-defined]
    wx_mod.DF_BITMAP = 2  # type: ignore[attr-defined]
    wx_mod.DF_DIB = 8  # type: ignore[attr-defined]
    wx_mod.DF_FILENAME = 15  # type: ignore[attr-defined]
    wx_mod.BITMAP_TYPE_PNG = 15  # type: ignore[attr-defined]
    wx_mod.IMAGE_QUALITY_HIGH = 1  # type: ignore[attr-defined]
    wx_mod.FD_OPEN = 1  # type: ignore[attr-defined]
    wx_mod.FD_SAVE = 2  # type: ignore[attr-defined]
    wx_mod.FD_OVERWRITE_PROMPT = 4  # type: ignore[attr-defined]
    wx_mod.FD_FILE_MUST_EXIST = 16  # type: ignore[attr-defined]
    wx_mod.FD_MULTIPLE = 512  # type: ignore[attr-defined]
    wx_mod.WXK_ESCAPE = 27  # type: ignore[attr-defined]
    wx_mod.WXK_F1 = 340  # type: ignore[attr-defined]
    wx_mod.WXK_DELETE = 127  # type: ignore[attr-defined]
    wx_mod.CallAfter = lambda fn, *a, **kw: fn(*a, **kw)  # type: ignore[attr-defined]
    sys.modules.setdefault("wx", wx_mod)

    # 12. gui, gui.guiHelper, gui.settingsDialogs, gui.message
    gui_mod = types.ModuleType("gui")
    gui_helper_mod = types.ModuleType("gui.guiHelper")
    gui_helper_mod.BORDER_FOR_DIALOGS = 10  # type: ignore[attr-defined]

    class _BoxSizerHelper:
        def __init__(self, parent, orientation=0, sizer=None) -> None:
            self._parent = parent
            self.sizer = sizer if sizer is not None else _BoxSizer(orientation)

        def addItem(self, item, **kwargs):
            self.sizer.Add(item)
            return item

        def addLabeledControl(self, labelText: str, wxCtrlClass, *args, **kwargs):
            lbl = _StaticText(self._parent, label=labelText)
            ctrl = wxCtrlClass(self._parent, *args, **kwargs)
            ctrl._associated_label = labelText
            self.sizer.Add(lbl)
            self.sizer.Add(ctrl)
            return ctrl

    gui_helper_mod.BoxSizerHelper = _BoxSizerHelper  # type: ignore[attr-defined]

    sd_mod = types.ModuleType("gui.settingsDialogs")

    class _SettingsPanel(_Panel):
        title = ""

        def makeSettings(self, settingsSizer) -> None:
            pass

        def onSave(self) -> None:
            pass

    class _NVDASettingsDialog:
        categoryClasses: List[type] = []

    sd_mod.SettingsPanel = _SettingsPanel  # type: ignore[attr-defined]
    sd_mod.NVDASettingsDialog = _NVDASettingsDialog  # type: ignore[attr-defined]

    msg_mod = types.ModuleType("gui.message")
    msg_mod.DialogType = types.SimpleNamespace(STANDARD=0, WARNING=1, ERROR=2)  # type: ignore[attr-defined]
    msg_mod.DefaultButtonSet = types.SimpleNamespace(YES_NO=1, OK_CANCEL=2)  # type: ignore[attr-defined]
    msg_mod.ReturnCode = types.SimpleNamespace(OK=1, CANCEL=2, YES=3, NO=4)  # type: ignore[attr-defined]

    class _MessageDialog:
        next_return = msg_mod.ReturnCode.YES

        def __init__(self, *args, **kwargs) -> None:
            self.args = args

        def ShowModal(self) -> int:
            return self.next_return

        def Destroy(self) -> None:
            pass

    msg_mod.MessageDialog = _MessageDialog  # type: ignore[attr-defined]

    class _SysTrayIcon(_EvtHandler):
        def __init__(self) -> None:
            super().__init__()
            self.toolsMenu = _Menu()

    class _MainFrame(_Window):
        def __init__(self) -> None:
            super().__init__()
            self.sysTrayIcon = _SysTrayIcon()
            self.pre_popup_calls = 0
            self.post_popup_calls = 0

        def prePopup(self) -> None:
            self.pre_popup_calls += 1

        def postPopup(self) -> None:
            self.post_popup_calls += 1

        def popupSettingsDialog(self, _dlg_cls, _panel_cls=None) -> None:
            pass

    gui_mod.mainFrame = _MainFrame()  # type: ignore[attr-defined]
    gui_mod.guiHelper = gui_helper_mod  # type: ignore[attr-defined]
    gui_mod.settingsDialogs = sd_mod  # type: ignore[attr-defined]
    gui_mod.message = msg_mod  # type: ignore[attr-defined]

    sys.modules.setdefault("gui", gui_mod)
    sys.modules.setdefault("gui.guiHelper", gui_helper_mod)
    sys.modules.setdefault("gui.settingsDialogs", sd_mod)
    sys.modules.setdefault("gui.message", msg_mod)


_install_nvda_stubs()


@pytest.fixture(autouse=True, scope="session")
def block_network():
    """Strictly block ALL socket/network creation across the entire pytest session."""
    orig_socket = socket.socket
    orig_create = socket.create_connection
    orig_getaddrinfo = socket.getaddrinfo

    def _blocked(*args, **kwargs):
        raise RuntimeError(
            "Network access is strictly forbidden! NVDA QR Kit must operate 100% offline."
        )

    socket.socket = _blocked  # type: ignore[assignment]
    socket.create_connection = _blocked  # type: ignore[assignment]
    socket.getaddrinfo = _blocked  # type: ignore[assignment]
    try:
        yield
    finally:
        socket.socket = orig_socket  # type: ignore[assignment]
        socket.create_connection = orig_create  # type: ignore[assignment]
        socket.getaddrinfo = orig_getaddrinfo  # type: ignore[assignment]


@pytest.fixture
def isolated_nvda_env(tmp_path: Path):
    """Provide an isolated NVDA configPath and reset stub state per test."""
    import NVDAState
    import config
    import globalVars
    import gui
    import tones
    import ui
    import utils.security
    import wx

    old_path = globalVars.appArgs.configPath
    old_disk = NVDAState._allow_disk
    old_sec = utils.security._secure_desktop

    globalVars.appArgs.configPath = str(tmp_path)
    NVDAState._allow_disk = True
    utils.security._secure_desktop = False
    config.conf.clear()
    config.conf.spec.clear()
    config.conf.profiles = [{}]
    config.configSections.registered.clear()
    ui.messages.clear()
    tones.beeps.clear()
    wx.TheClipboard.Clear()
    gui.settingsDialogs.NVDASettingsDialog.categoryClasses.clear()
    gui.mainFrame.sysTrayIcon.toolsMenu.items.clear()
    gui.mainFrame.pre_popup_calls = 0
    gui.mainFrame.post_popup_calls = 0

    yield tmp_path

    globalVars.appArgs.configPath = old_path
    NVDAState._allow_disk = old_disk
    utils.security._secure_desktop = old_sec
