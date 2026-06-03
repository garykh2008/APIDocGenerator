from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit
from ui.utils.native_window import NativeWindowMixin
from ui.utils.icon_manager import icon_manager
from ui.styles.theme_manager import theme_manager

VERSION = "1.1"

class PreviewWindow(NativeWindowMixin, QMainWindow):
    """A separate window for Markdown preview."""
    def __init__(self, parent=None):
        super().__init__()
        self.main_win = parent
        self.setWindowTitle(f"Markdown Preview v{VERSION} - API Doc Generator")
        self.resize(800, 800)
        self.setup_native_window(title_bar_height=45)
        self._init_ui()
        self.apply_styles()

    def _init_ui(self):
        self.central = QWidget(); self.central.setObjectName("centralWidget")
        self.setCentralWidget(self.central); self.ly = QVBoxLayout(self.central)
        self.ly.setContentsMargins(15, 10, 15, 15)

        # Header for Floating Window
        hh = QHBoxLayout()
        self.title_label = QLabel(f"Markdown Preview v{VERSION}")
        self.title_label.setStyleSheet("font-weight: bold;")
        hh.addWidget(self.title_label); hh.addStretch()

        self.btn_mode = QPushButton("Show Rendered")
        self.btn_copy = QPushButton("Copy MD")
        self.btn_back = QPushButton("Attach to Main")

        hh.addWidget(self.btn_mode); hh.addWidget(self.btn_copy); hh.addWidget(self.btn_back)
        self.ly.addLayout(hh)

        self.preview_text = QTextEdit(); self.preview_text.setReadOnly(True)
        self.ly.addWidget(self.preview_text)

        # Title bar buttons for floating window
        self.title_bar = QWidget(); self.title_bar.setFixedHeight(45); t_ly = QHBoxLayout(self.title_bar)
        t_ly.setContentsMargins(15, 0, 0, 0)
        self.win_title = QLabel(f"Preview Window v{VERSION}"); t_ly.addWidget(self.win_title); t_ly.addStretch()
        self.btn_min = self._create_win_btn("min", self.showMinimized)
        self.btn_max = self._create_win_btn("max", self._toggle_maximize)
        self.btn_close = self._create_win_btn("close", self.close, True)
        t_ly.addWidget(self.btn_min); t_ly.addWidget(self.btn_max); t_ly.addWidget(self.btn_close)

        # We insert the custom title bar at the top of the main layout
        self.ly.insertWidget(0, self.title_bar)

    def _create_win_btn(self, n, cb, is_c=False):
        b = QPushButton(); b.setFixedSize(45, 45); b.setFlat(True); b.clicked.connect(cb); b.setProperty("icon_name", n); b.setObjectName("winBtnClose" if is_c else "winBtn"); return b

    def _toggle_maximize(self):
        if self.isMaximized(): self.showNormal()
        else: self.showMaximized()
        self.apply_styles()

    def apply_styles(self):
        bg, fg, acc, br, sc = [theme_manager.get_color(k) for k in ["bg_primary", "fg_primary", "accent", "border", "bg_secondary"]]
        self.apply_mica(dark_mode=theme_manager.current_theme_name != "ocean")
        ui_font = theme_manager.get_ui_font_base().family()
        mono_font = theme_manager.get_mono_font().family()

        scroll_qss = f"QScrollBar:vertical {{ border: none; background: {sc}; width: 10px; margin: 0px; }} QScrollBar::handle:vertical {{ background: {br}; min-height: 20px; border-radius: 5px; }} QScrollBar::handle:vertical:hover {{ background: {acc}; }} QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }} QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: none; }} QScrollBar:horizontal {{ border: none; background: {sc}; height: 10px; margin: 0px; }} QScrollBar::handle:horizontal {{ background: {br}; min-width: 20px; border-radius: 5px; }} QScrollBar::handle:horizontal:hover {{ background: {acc}; }} QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0px; }} QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{ background: none; }}"

        self.setStyleSheet(f"""
            QWidget {{ background-color: {bg}; color: {fg}; font-family: '{ui_font}'; }}
            {scroll_qss}
        """)
        self.title_bar.setStyleSheet(f"background: transparent;")
        self.win_title.setStyleSheet(f"font-weight: bold;")

        for b, n in [(self.btn_min, "min"), (self.btn_max, "max" if not self.isMaximized() else "restore"), (self.btn_close, "close")]:
            b.setIcon(icon_manager.load_icon(n, fg, 16))
            b.setStyleSheet(f"QPushButton{{border:none;background:transparent;}}QPushButton:hover{{background:{'#e81123' if n=='close' else 'rgba(128,128,128,0.2)'};}}")

        iq = f"QTextEdit {{ background: {sc}; color: {fg}; border: 1px solid {br}; border-radius: 4px; padding: 5px; font-family: '{ui_font}'; }}"
        iq_mono = iq.replace(f"font-family: '{ui_font}'", f"font-family: '{mono_font}'")

        if self.main_win.preview_rendered:
            self.preview_text.setStyleSheet(iq + scroll_qss)
        else:
            self.preview_text.setStyleSheet(iq_mono + scroll_qss)

        bq = f"QPushButton {{ background: {acc}; color: {theme_manager.get_color('fg_on_accent')}; border-radius: 6px; font-weight: bold; border: none; padding: 5px 15px; font-family: '{ui_font}'; }} QPushButton:hover {{ background: {fg}; color: {bg}; }}"
        for b in [self.btn_mode, self.btn_copy, self.btn_back]: b.setStyleSheet(bq)

    def closeEvent(self, event):
        if self.main_win:
            self.main_win.attach_preview()
        event.accept()
