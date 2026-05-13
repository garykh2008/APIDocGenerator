from PySide6.QtGui import QColor, QFont
from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QApplication

class ThemeManager(QObject):
    """A 100% portable theme engine."""
    _instance = None
    theme_changed = Signal()
    font_changed = Signal()

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ThemeManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized: return
        super().__init__() # Initialize QObject base once
        self._initialized = True
        self.current_theme_name = "nord"
        self._init_nord_palette()

    def set_theme(self, theme_name):
        self.current_theme_name = theme_name
        themes = {
            "nord": self._init_nord_palette, "cyber": self._init_cyber_palette,
            "ocean": self._init_ocean_light_palette, "dracula": self._init_dracula_palette
        }
        init_func = themes.get(theme_name, self._init_nord_palette)
        init_func()
        self.theme_changed.emit()

    def get_color(self, key): return self.palette.get(key, "#FF00FF")

    def get_font(self, size_pt=10.5, weight=QFont.Normal, italic=False):
        """Returns a High-DPI optimized font."""
        font = QFont()
        font.setFamilies(["Segoe UI", "Microsoft JhengHei UI", "sans-serif"])
        font.setPointSizeF(size_pt)
        font.setWeight(weight)
        font.setItalic(italic)
        font.setStyleStrategy(QFont.PreferAntialias | QFont.PreferQuality)
        return font

    def get_mono_font(self, size_pt=10):
        """Returns a monospaced font for code areas."""
        font = QFont()
        font.setFamilies(["Consolas", "Cascadia Code", "Courier New", "monospace"])
        font.setPointSizeF(size_pt)
        font.setStyleStrategy(QFont.PreferAntialias | QFont.PreferQuality)
        return font

    def get_ui_font_base(self): return self.get_font(10.5, QFont.Normal)
    def get_ui_font_large(self): return self.get_font(12.5, QFont.DemiBold)
    def get_ui_font_small(self): return self.get_font(9.5, QFont.Normal)

    def get_scrollbar_style(self):
        bg_sub = self.get_color("bg_secondary")
        border = self.get_color("border")
        accent = self.get_color("accent")
        
        return f"""
            QScrollBar:vertical {{
                border: none; background: {bg_sub};
                width: 10px; margin: 0px;
            }}
            QScrollBar::handle:vertical {{
                background: {border}; min-height: 30px; border-radius: 5px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: {accent};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
                background: none;
            }}
            QScrollBar:horizontal {{
                border: none; background: {bg_sub};
                height: 10px; margin: 0px;
            }}
            QScrollBar::handle:horizontal {{
                background: {border}; min-width: 30px; border-radius: 5px;
            }}
            QScrollBar::handle:horizontal:hover {{
                background: {accent};
            }}
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
                width: 0px;
            }}
            QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
                background: none;
            }}
            QCornerWidget {{ background: {bg_sub}; border: none; }}
        """

    def get_combobox_style(self, arrow_url=""):
        bg = self.get_color("bg_primary")
        bg_sec = self.get_color("bg_secondary")
        fg = self.get_color("fg_primary")
        border = self.get_color("border")
        accent = self.get_color("accent")
        
        return f"""
            QComboBox {{
                background-color: {bg_sec};
                border: 1px solid {border};
                border-radius: 4px;
                padding: 5px;
                color: {fg};
            }}
            QComboBox::drop-down {{ 
                border: none;
                width: 24px;
            }}
            QComboBox::down-arrow {{
                image: {arrow_url};
                width: 14px;
                height: 14px;
                margin-right: 8px;
            }}
            QComboBox QAbstractItemView {{
                background-color: {bg};
                color: {fg};
                border: 1px solid {border};
                selection-background-color: {accent};
                selection-color: white;
            }}
        """

    def get_tooltip_style(self):
        bg = self.get_color("bg_primary")
        fg = self.get_color("fg_primary")
        border = self.get_color("border")
        
        return f"""
            QToolTip {{
                background-color: {bg};
                color: {fg};
                border: 1px solid {border};
                border-radius: 0px; 
                padding: 3px 6px;
                margin: 0px;
                opacity: 255;
            }}
        """

    def get_hover_color(self):
        return self.get_color("hover_bg")

    def _init_nord_palette(self):
        self.palette = {
            "bg_primary": "#2E3440", "bg_secondary": "#3B4252", 
            "fg_primary": "#ECEFF4", "fg_on_accent": "#2E3440",
            "accent": "#88C0D0", "border": "#4C566A",
            "hover_bg": "rgba(255, 255, 255, 0.15)"
        }
    def _init_cyber_palette(self):
        self.palette = {
            "bg_primary": "#0D1117", "bg_secondary": "#161B22",
            "fg_primary": "#C9D1D9", "fg_on_accent": "#FFFFFF",
            "accent": "#58A6FF", "border": "#30363D",
            "hover_bg": "rgba(255, 255, 255, 0.15)"
        }
    def _init_dracula_palette(self):
        self.palette = {
            "bg_primary": "#282A36", "bg_secondary": "#44475A",
            "fg_primary": "#F8F8F2", "fg_on_accent": "#282A36",
            "accent": "#BD93F9", "border": "#6272A4",
            "hover_bg": "rgba(255, 255, 255, 0.15)"
        }
    def _init_ocean_light_palette(self):
        self.palette = {
            "bg_primary": "#F0F4F8", "bg_secondary": "#E1E8F0",
            "fg_primary": "#1A365D", "fg_on_accent": "#FFFFFF",
            "accent": "#3182CE", "border": "#CBD5E0",
            "hover_bg": "rgba(0, 0, 0, 0.1)"
        }

theme_manager = ThemeManager()