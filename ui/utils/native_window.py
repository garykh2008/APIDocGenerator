import ctypes
from ctypes import c_int, c_long, c_void_p, Structure, POINTER
from ctypes.wintypes import HWND, RECT, POINT, MSG, DWORD, UINT
from PySide6.QtCore import Qt
import sys

# --- Windows API Constants ---
WM_NCCALCSIZE = 0x0083
WM_NCHITTEST = 0x0084
WM_ACTIVATE = 0x0006

HTNOWHERE = 0
HTCLIENT = 1
HTCAPTION = 2
HTSYSMENU = 3
HTMINBUTTON = 8
HTMAXBUTTON = 9
HTLEFT = 10
HTRIGHT = 11
HTTOP = 12
HTTOPLEFT = 13
HTTOPRIGHT = 14
HTBOTTOM = 15
HTBOTTOMLEFT = 16
HTBOTTOMRIGHT = 17
HTBORDER = 18

GWL_STYLE = -16
WS_CAPTION = 0x00C00000
WS_THICKFRAME = 0x00040000
WS_MINIMIZEBOX = 0x00020000
WS_MAXIMIZEBOX = 0x00010000
WS_SYSMENU = 0x00080000

SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_FRAMECHANGED = 0x0020

DWMWA_USE_IMMERSIVE_DARK_MODE = 20
DWMWA_SYSTEMBACKDROP_TYPE = 38
DWMWA_WINDOW_CORNER_PREFERENCE = 33

DWMSBT_MAINWINDOW = 2 # Mica
DWMWCP_ROUND = 2

class MARGINS(Structure):
    _fields_ = [("cxLeftWidth", c_int), ("cxRightWidth", c_int),
                ("cyTopHeight", c_int), ("cyBottomHeight", c_int)]

try:
    dwmapi = ctypes.windll.dwmapi
    user32 = ctypes.windll.user32
except AttributeError:
    # Not on Windows
    dwmapi = None
    user32 = None

def is_win11():
    try: return sys.getwindowsversion().build >= 22000
    except: return False

class NativeWindowMixin:
    """
    A 100% portable mixin to enable native Windows 10/11 features.
    No internal dependencies on project-specific modules.
    """
    
    def setup_native_window(self, title_bar_height=35):
        """Standard entry point for window setup."""
        self._title_bar_height = title_bar_height
        self._border_width = 5
        
        self.setWindowFlags(self.windowFlags() & ~Qt.FramelessWindowHint | Qt.Window)
        self.winId() 

        if not user32 or not dwmapi:
            return

        hwnd = HWND(int(self.winId()))
        
        style = user32.GetWindowLongW(hwnd, GWL_STYLE)
        user32.SetWindowLongW(hwnd, GWL_STYLE, style | WS_CAPTION | WS_THICKFRAME | WS_MINIMIZEBOX | WS_MAXIMIZEBOX | WS_SYSMENU)
        user32.SetWindowPos(hwnd, None, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_FRAMECHANGED)
        
        margins = MARGINS(-1, -1, -1, -1)
        dwmapi.DwmExtendFrameIntoClientArea(hwnd, ctypes.byref(margins))
        self.setAttribute(Qt.WA_TranslucentBackground)

    def apply_mica(self, dark_mode=True):
        """Applies Mica effect and immersion attributes."""
        if not is_win11(): return
        hwnd = HWND(int(self.winId()))
        val = c_int(1 if dark_mode else 0)
        dwmapi.DwmSetWindowAttribute(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, ctypes.byref(val), ctypes.sizeof(val))
        backdrop = c_int(DWMSBT_MAINWINDOW)
        dwmapi.DwmSetWindowAttribute(hwnd, DWMWA_SYSTEMBACKDROP_TYPE, ctypes.byref(backdrop), ctypes.sizeof(backdrop))
        corner = c_int(DWMWCP_ROUND)
        dwmapi.DwmSetWindowAttribute(hwnd, DWMWA_WINDOW_CORNER_PREFERENCE, ctypes.byref(corner), ctypes.sizeof(corner))

    def nativeEvent(self, eventType, message):
        if eventType != b"windows_generic_MSG":
            return super().nativeEvent(eventType, message)
        msg = ctypes.cast(int(message), POINTER(MSG)).contents
        if msg.message == WM_NCCALCSIZE: return True, 0
        if msg.message == WM_NCHITTEST:
            pt = self.mapFromGlobal(self.cursor().pos()) 
            lx, ly = pt.x(), pt.y()
            w, h, bw = self.width(), self.height(), self._border_width
            if ly < bw:
                if lx < bw: return True, HTTOPLEFT
                if lx > w - bw: return True, HTTOPRIGHT
                return True, HTTOP
            if ly > h - bw:
                if lx < bw: return True, HTBOTTOMLEFT
                if lx > w - bw: return True, HTBOTTOMRIGHT
                return True, HTBOTTOM
            if lx < bw: return True, HTLEFT
            if lx > w - bw: return True, HTRIGHT
            if ly < self._title_bar_height:
                child = self.childAt(pt)
                if child:
                    # Search up the tree for interactive widgets
                    curr = child
                    while curr:
                        cname = curr.metaObject().className()
                        if cname in ["QPushButton", "QComboBox", "QLineEdit", "QToolButton", "QDockWidget"]:
                            return False, 0
                        curr = curr.parentWidget()
                return True, HTCAPTION
            return True, HTCLIENT
        return super().nativeEvent(eventType, message)
