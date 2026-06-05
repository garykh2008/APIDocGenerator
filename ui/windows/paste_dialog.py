from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QTextEdit, QPushButton, QLabel, QWidget
from PySide6.QtCore import Qt
from ui.styles.theme_manager import theme_manager
from ui.utils.native_window import NativeWindowMixin
from ui.utils.icon_manager import icon_manager

class PasteCodeDialog(NativeWindowMixin, QDialog):
    def __init__(self, parent=None, title="Paste C Code"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(500, 400)
        self.setup_native_window(title_bar_height=45)
        self._init_ui(title)
        self.apply_styles()
        theme_manager.theme_changed.connect(self.apply_styles)

    def _init_ui(self, title):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        self.title_bar = QWidget()
        self.title_bar.setFixedHeight(45)
        t_ly = QHBoxLayout(self.title_bar)
        t_ly.setContentsMargins(15, 0, 0, 0)

        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("font-weight: bold;")
        t_ly.addWidget(self.title_label)
        t_ly.addStretch()

        self.btn_close = QPushButton()
        self.btn_close.setFixedSize(45, 45)
        self.btn_close.setFlat(True)
        self.btn_close.clicked.connect(self.reject)
        self.btn_close.setProperty("icon_name", "close")
        self.btn_close.setObjectName("winBtnClose")
        t_ly.addWidget(self.btn_close)

        self.main_layout.addWidget(self.title_bar)

        content = QWidget()
        c_ly = QVBoxLayout(content)
        c_ly.setContentsMargins(15, 15, 15, 15)
        c_ly.setSpacing(10)

        self.label = QLabel("Paste raw C code below:")
        c_ly.addWidget(self.label)

        self.text_edit = QTextEdit()
        self.text_edit.setAcceptRichText(False)
        self.text_edit.setPlaceholderText("e.g.\nstruct MyStruct {\n    int a;\n    char *b; /* description */\n};")
        c_ly.addWidget(self.text_edit)

        btn_layout = QHBoxLayout()
        self.btn_ok = QPushButton("Parse")
        self.btn_ok.clicked.connect(self.accept)
        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.clicked.connect(self.reject)

        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_ok)
        btn_layout.addWidget(self.btn_cancel)
        c_ly.addLayout(btn_layout)

        self.main_layout.addWidget(content)

    def apply_styles(self):
        bg = theme_manager.get_color("bg_primary")
        fg = theme_manager.get_color("fg_primary")
        acc = theme_manager.get_color("accent")
        br = theme_manager.get_color("border")
        sc = theme_manager.get_color("bg_secondary")
        ui_font = theme_manager.get_ui_font_base().family()
        mono_font = theme_manager.get_mono_font().family()

        self.apply_mica(dark_mode=theme_manager.current_theme_name != "ocean")

        self.setStyleSheet(f"""
            QDialog {{ background-color: {bg}; color: {fg}; font-family: '{ui_font}'; }}
            QLabel {{ color: {fg}; font-family: '{ui_font}'; background: transparent; }}
            QTextEdit {{
                background: {sc}; color: {fg}; border: 1px solid {br};
                border-radius: 4px; padding: 5px; font-family: '{mono_font}';
            }}
            QPushButton {{
                background: {acc}; color: {theme_manager.get_color('fg_on_accent')};
                border-radius: 6px; font-weight: bold; border: none; padding: 5px 15px;
                font-family: '{ui_font}';
            }}
            QPushButton:hover {{
                background: {fg}; color: {bg};
            }}
            QPushButton#winBtnClose {{
                background: transparent;
                border-radius: 0px;
                padding: 0px;
            }}
            QPushButton#winBtnClose:hover {{
                background: #e81123;
            }}
        """)

        self.btn_close.setIcon(icon_manager.load_icon("close", fg, 16))

    def get_text(self):
        return self.text_edit.toPlainText()
