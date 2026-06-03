import re
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QTextEdit, QHeaderView, QTableWidgetItem,
    QScrollArea, QFrame
)
from PySide6.QtCore import QTimer
from ui.utils.icon_manager import icon_manager
from ui.widgets.modern_table import ModernTableWidget

class APIEditorWidget(QWidget):
    """Encapsulates the editor for a single API entry with a modern, flattened layout."""
    def __init__(self, main_win):
        super().__init__()
        self.main_win = main_win
        self.struct_blocks = []
        self.enum_blocks = []
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # 1. Basic Info Row
        top_box = QHBoxLayout()
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("API Name (e.g., rtw_phl_api)")
        self.name_edit.textChanged.connect(self.main_win.update_preview)

        self.cat_combo = QComboBox()
        self.cat_combo.addItems(["PHL API", "Exported API", "General"])
        self.cat_combo.currentTextChanged.connect(self.main_win.update_preview)

        top_box.addWidget(QLabel("Name:"))
        top_box.addWidget(self.name_edit, 2)
        top_box.addWidget(QLabel("Category:"))
        top_box.addWidget(self.cat_combo, 1)
        layout.addLayout(top_box)

        # 2. Prototype Section
        proto_header = QHBoxLayout()
        proto_header.addWidget(QLabel("Prototype (C Function Signature):"))
        proto_header.addStretch()
        self.btn_parse = QPushButton("Parse Parameters")
        self.btn_parse.setFixedHeight(24)
        self.btn_parse.clicked.connect(self.parse_prototype)
        proto_header.addWidget(self.btn_parse)
        layout.addLayout(proto_header)

        self.proto_edit = QTextEdit()
        self.proto_edit.setPlaceholderText("enum rtw_phl_status\nrtw_phl_api(void *phl, ...)")
        self.proto_edit.setFixedHeight(80)
        self.proto_edit.textChanged.connect(self.main_win.update_preview)
        layout.addWidget(self.proto_edit)

        # 3. Description & Source Row
        row2 = QHBoxLayout()
        self.desc_edit = QLineEdit()
        self.desc_edit.setPlaceholderText("Description (use ; for line breaks)")
        self.desc_edit.textChanged.connect(self.main_win.update_preview)
        row2.addWidget(QLabel("Desc:"))
        row2.addWidget(self.desc_edit, 3)

        self.source_edit = QLineEdit()
        self.source_edit.setPlaceholderText("Source File/Module...")
        self.source_edit.textChanged.connect(self.main_win.update_preview)
        row2.addWidget(QLabel("Source:"))
        row2.addWidget(self.source_edit, 1)
        layout.addLayout(row2)

        # 4. Detailed Sections (Flattened Scroll View)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll_content = QWidget()
        self.scroll_ly = QVBoxLayout(self.scroll_content)
        self.scroll_ly.setContentsMargins(0, 10, 5, 10)
        self.scroll_ly.setSpacing(20)

        # - Parameters Section
        self.scroll_ly.addLayout(self._create_section_header("Parameters"))
        self.param_table = ModernTableWidget(0, 2, self.main_win, "param")
        self.param_table.setHorizontalHeaderLabels(["Parameter Name", "Description"])
        self.param_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.param_table.itemChanged.connect(self.main_win.update_preview)
        self.scroll_ly.addWidget(self.param_table)

        pb = QHBoxLayout()
        self.btn_add_p = QPushButton("Add Param"); self.btn_add_p.clicked.connect(lambda: self.param_table.add_row())
        self.btn_rem_p = QPushButton("Remove Selected"); self.btn_rem_p.clicked.connect(lambda: self.param_table.remove_row())
        pb.addWidget(self.btn_add_p); pb.addWidget(self.btn_rem_p); pb.addStretch()
        self.scroll_ly.addLayout(pb)

        # - Structures Section
        self.scroll_ly.addSpacing(10)
        self.scroll_ly.addLayout(self._create_section_header("Structures"))
        self.btn_new_s = QPushButton("Add New Structure"); self.btn_new_s.clicked.connect(self.add_struct_block)
        self.scroll_ly.addWidget(self.btn_new_s)
        self.s_container = QWidget(); self.s_list_layout = QVBoxLayout(self.s_container); self.s_list_layout.setContentsMargins(0, 0, 0, 0); self.s_list_layout.setSpacing(15)
        self.scroll_ly.addWidget(self.s_container)

        # - Enums Section
        self.scroll_ly.addSpacing(10)
        self.scroll_ly.addLayout(self._create_section_header("Enums"))
        self.btn_new_e = QPushButton("Add New Enum"); self.btn_new_e.clicked.connect(self.add_enum_block)
        self.scroll_ly.addWidget(self.btn_new_e)
        self.e_container = QWidget(); self.e_list_layout = QVBoxLayout(self.e_container); self.e_list_layout.setContentsMargins(0, 0, 0, 0); self.e_list_layout.setSpacing(15)
        self.scroll_ly.addWidget(self.e_container)

        self.scroll_ly.addStretch()
        self.scroll.setWidget(self.scroll_content)
        layout.addWidget(self.scroll)

    def _create_section_header(self, text):
        ly = QHBoxLayout()
        lbl = QLabel(f"<b>{text.upper()}</b>")
        lbl.setStyleSheet("color: #3182ce; letter-spacing: 1px;")
        line = QFrame(); line.setFrameShape(QFrame.HLine); line.setFrameShadow(QFrame.Sunken)
        line.setStyleSheet("background: rgba(128,128,128,0.2);")
        ly.addWidget(lbl)
        ly.addWidget(line, 1)
        return ly

    def parse_prototype(self):
        txt = self.proto_edit.toPlainText().strip()
        match = re.search(r'\((.*)\)', txt, re.DOTALL)
        if match:
            params_raw = match.group(1).split(',')
            for p in params_raw:
                p = p.strip()
                if not p or p == "void": continue
                # Basic heuristic: last word is the name
                parts = p.split()
                name = parts[-1].strip('*').strip()
                # Check if already exists
                exists = False
                for r in range(self.param_table.rowCount()):
                    if self.param_table.item(r, 0) and self.param_table.item(r, 0).text() == name:
                        exists = True; break
                if not exists:
                    row = self.param_table.rowCount(); self.param_table.insertRow(row)
                    self.param_table.setItem(row, 0, QTableWidgetItem(name))
                    self.param_table.setItem(row, 1, QTableWidgetItem(""))
            self.main_win.update_preview()

    def add_struct_block(self):
        block = QFrame(); block.setFrameShape(QFrame.StyledPanel); ly = QVBoxLayout(block)
        header = QHBoxLayout(); ne = QLineEdit(); ne.setPlaceholderText("struct name")
        ne.textChanged.connect(self.main_win.update_preview)
        header.addWidget(QLabel("Struct Name:")); header.addWidget(ne)
        bd = QPushButton(); bd.setFixedSize(30, 30); bd.setIcon(icon_manager.load_icon("close", "#e81123", 14))
        bd.clicked.connect(lambda: self.remove_struct_block(block)); header.addWidget(bd); ly.addLayout(header)

        tb = ModernTableWidget(0, 3, self.main_win, "struct"); tb.setHorizontalHeaderLabels(["Member", "Type", "Desc."])
        tb.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tb.itemChanged.connect(self.main_win.update_preview); ly.addWidget(tb)

        bs = QHBoxLayout(); ab = QPushButton("Add Member"); ab.clicked.connect(lambda: tb.add_row())
        rb = QPushButton("Remove Selected"); rb.clicked.connect(lambda: tb.remove_row())
        bs.addWidget(ab); bs.addWidget(rb); bs.addStretch(); ly.addLayout(bs)

        self.s_list_layout.addWidget(block)
        block_data = {"widget": block, "name_edit": ne, "table": tb, "btns": [ab, rb, bd]}
        self.struct_blocks.append(block_data); self.main_win.apply_styles(); self.main_win.update_preview()
        return block_data

    def remove_struct_block(self, widget):
        for b in self.struct_blocks[:]:
            if b["widget"] == widget: self.struct_blocks.remove(b); widget.deleteLater(); break
        QTimer.singleShot(100, self.main_win.update_preview)

    def add_enum_block(self):
        block = QFrame(); block.setFrameShape(QFrame.StyledPanel); ly = QVBoxLayout(block)
        header = QHBoxLayout(); ne = QLineEdit(); ne.setPlaceholderText("enum name")
        ne.textChanged.connect(self.main_win.update_preview)
        header.addWidget(QLabel("Enum Name:")); header.addWidget(ne)
        bd = QPushButton(); bd.setFixedSize(30, 30); bd.setIcon(icon_manager.load_icon("close", "#e81123", 14))
        bd.clicked.connect(lambda: self.remove_enum_block(block)); header.addWidget(bd); ly.addLayout(header)

        tb = ModernTableWidget(0, 2, self.main_win, "enum"); tb.setHorizontalHeaderLabels(["Member", "Value"])
        tb.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tb.itemChanged.connect(self.main_win.update_preview); ly.addWidget(tb)

        bs = QHBoxLayout(); ab = QPushButton("Add Item"); ab.clicked.connect(lambda: tb.add_row())
        rb = QPushButton("Remove Selected"); rb.clicked.connect(lambda: tb.remove_row())
        bs.addWidget(ab); bs.addWidget(rb); bs.addStretch(); ly.addLayout(bs)

        self.e_list_layout.addWidget(block)
        block_data = {"widget": block, "name_edit": ne, "table": tb, "btns": [ab, rb, bd]}
        self.enum_blocks.append(block_data); self.main_win.apply_styles(); self.main_win.update_preview()
        return block_data

    def remove_enum_block(self, widget):
        for b in self.enum_blocks[:]:
            if b["widget"] == widget: self.enum_blocks.remove(b); widget.deleteLater(); break
        QTimer.singleShot(100, self.main_win.update_preview)
