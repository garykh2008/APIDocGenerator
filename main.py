import sys
import signal
import json
import re
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QPushButton, QLineEdit, QComboBox, QTableWidget, 
    QTableWidgetItem, QTextEdit, QHeaderView, QFileDialog, QCompleter,
    QTabWidget, QScrollArea, QFrame, QTabBar
)
from PySide6.QtCore import Qt, QSize, QTimer, QStringListModel
from PySide6.QtGui import QTextCursor, QIcon
from ui.utils.native_window import NativeWindowMixin
from ui.utils.icon_manager import icon_manager
from ui.styles.theme_manager import theme_manager
from core.config_manager import config_manager

# --- Constants & Templates ---

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang='en'>
<head>
    <meta charset='UTF-8'>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {{ font-family: 'Segoe UI', system-ui, sans-serif; margin: 0; display: flex; background: #f8fafc; color: #334155; line-height: 1.6; }}
        #sidebar {{ width: 280px; background: #1e293b; color: white; height: 100vh; position: fixed; padding: 30px 20px; box-sizing: border-box; overflow-y: auto; }}
        #sidebar h3 {{ font-size: 1.2rem; margin-bottom: 20px; border-bottom: 1px solid #334155; padding-bottom: 10px; color: #f1f5f9; }}
        #sidebar a {{ display: block; color: #94a3b8; text-decoration: none; padding: 8px 12px; border-radius: 6px; margin-bottom: 5px; transition: 0.2s; }}
        #sidebar a:hover {{ background: rgba(255,255,255,0.1); color: white; }}
        #content {{ margin-left: 280px; padding: 60px 80px; flex: 1; max-width: 1000px; background: white; min-height: 100vh; }}
        .api-sec {{ margin-bottom: 80px; border-bottom: 2px solid #f1f5f9; padding-bottom: 40px; }}
        h2 {{ font-size: 2rem; color: #0f172a; border-left: 6px solid #3182ce; padding-left: 20px; margin-bottom: 30px; }}
        h3 {{ font-size: 1.4rem; color: #3182ce; margin-top: 40px; border-bottom: 1px solid #eee; padding-bottom: 5px; }}
        h4 {{ font-size: 1.1rem; color: #2d3748; margin-top: 25px; }}
        .code-block {{ background: #0f172a; color: #e2e8f0; padding: 20px; border-radius: 8px; font-family: 'Consolas', monospace; white-space: pre; overflow-x: auto; margin: 15px 0; border: 1px solid #1e293b; }}
        table {{ border-collapse: collapse; width: 100%; margin: 25px 0; border-radius: 8px; overflow: hidden; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); }}
        th, td {{ padding: 14px 18px; text-align: left; border-bottom: 1px solid #e2e8f0; }}
        th {{ background-color: #f8fafc; font-weight: 600; color: #475569; text-transform: uppercase; font-size: 0.85rem; }}
        tr:hover {{ background-color: #f0f9ff; transition: 0.2s; cursor: default; }}
        .tag {{ display: inline-block; background: #ebf8ff; color: #2c5282; padding: 4px 10px; border-radius: 5px; font-size: 0.85rem; font-weight: 600; margin-bottom: 15px; }}
        ul {{ padding-left: 25px; }}
        li {{ margin-bottom: 8px; }}
        code {{ background: #f1f5f9; color: #e53e3e; padding: 2px 5px; border-radius: 4px; font-family: monospace; }}
    </style>
</head>
<body>
    <div id='sidebar'>
        <h3>API List</h3>
        {sidebar_links}
    </div>
    <div id='content'>
        {main_content}
    </div>
</body>
</html>"""

# --- Widgets ---

class APIEditorWidget(QWidget):
    """Encapsulates the editor for a single API entry."""
    def __init__(self, main_win):
        super().__init__()
        self.main_win = main_win
        self.struct_blocks = []
        self.enum_blocks = []
        self._init_ui()

    def setup_ui(self):
        """Placeholder for backward compatibility during refactor if needed."""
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
        layout.addWidget(QLabel("Prototype (C Function Signature):"))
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

        # 4. Detailed Data Sub-Tabs
        self.sub_tabs = QTabWidget()
        
        # - Parameters Tab
        self.tab_params = QWidget()
        p_ly = QVBoxLayout(self.tab_params)
        self.param_table = QTableWidget(0, 2)
        self.param_table.setHorizontalHeaderLabels(["Parameter Name", "Description"])
        self.param_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.param_table.itemChanged.connect(self.main_win.update_preview)
        p_ly.addWidget(self.param_table)
        
        pb = QHBoxLayout()
        self.btn_add_p = QPushButton("Add Param")
        self.btn_add_p.clicked.connect(lambda: self.main_win._add_row(self.param_table))
        self.btn_rem_p = QPushButton("Remove Selected")
        self.btn_rem_p.clicked.connect(lambda: self.main_win._remove_row(self.param_table))
        pb.addWidget(self.btn_add_p)
        pb.addWidget(self.btn_rem_p)
        pb.addStretch()
        p_ly.addLayout(pb)
        self.sub_tabs.addTab(self.tab_params, "Parameters")

        # - Structures Tab
        self.tab_structs = QWidget()
        s_ly = QVBoxLayout(self.tab_structs)
        self.btn_new_s = QPushButton("Add New Structure")
        self.btn_new_s.clicked.connect(self.add_struct_block)
        s_ly.addWidget(self.btn_new_s)
        
        self.s_scroll = QScrollArea()
        self.s_scroll.setWidgetResizable(True)
        self.s_container = QWidget()
        self.s_list_layout = QVBoxLayout(self.s_container)
        self.s_list_layout.addStretch()
        self.s_scroll.setWidget(self.s_container)
        s_ly.addWidget(self.s_scroll)
        self.sub_tabs.addTab(self.tab_structs, "Structures")

        # - Enums Tab
        self.tab_enums = QWidget()
        e_ly = QVBoxLayout(self.tab_enums)
        self.btn_new_e = QPushButton("Add New Enum")
        self.btn_new_e.clicked.connect(self.add_enum_block)
        e_ly.addWidget(self.btn_new_e)
        
        self.e_scroll = QScrollArea()
        self.e_scroll.setWidgetResizable(True)
        self.e_container = QWidget()
        self.e_list_layout = QVBoxLayout(self.e_container)
        self.e_list_layout.addStretch()
        self.e_scroll.setWidget(self.e_container)
        e_ly.addWidget(self.e_scroll)
        self.sub_tabs.addTab(self.tab_enums, "Enums")

        layout.addWidget(self.sub_tabs)

    def add_struct_block(self):
        """Adds a dynamic block for a C struct definition."""
        block = QFrame()
        block.setFrameShape(QFrame.StyledPanel)
        ly = QVBoxLayout(block)
        
        header = QHBoxLayout()
        ne = QLineEdit()
        ne.setPlaceholderText("e.g., struct my_info")
        ne.textChanged.connect(self.main_win.update_preview)
        header.addWidget(QLabel("Struct Name:"))
        header.addWidget(ne)
        
        bd = QPushButton("X")
        bd.setFixedSize(25, 25)
        bd.clicked.connect(lambda: self.remove_struct_block(block))
        header.addWidget(bd)
        ly.addLayout(header)
        
        tb = QTableWidget(0, 3)
        tb.setHorizontalHeaderLabels(["Member", "Type", "Desc."])
        tb.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tb.setFixedHeight(120)
        tb.itemChanged.connect(self.main_win.update_preview)
        ly.addWidget(tb)
        
        bs = QHBoxLayout()
        ab = QPushButton("Add Member")
        ab.clicked.connect(lambda: self.main_win._add_row(tb))
        rb = QPushButton("Remove Selected")
        rb.clicked.connect(lambda: self.main_win._remove_row(tb))
        bs.addWidget(ab); bs.addWidget(rb); bs.addStretch()
        ly.addLayout(bs)
        
        self.s_list_layout.insertWidget(self.s_list_layout.count()-1, block)
        block_data = {"widget": block, "name_edit": ne, "table": tb, "btns": [ab, rb, bd]}
        self.struct_blocks.append(block_data)
        self.main_win.apply_styles()
        self.main_win.update_preview()
        return block_data

    def remove_struct_block(self, widget):
        for b in self.struct_blocks[:]:
            if b["widget"] == widget:
                self.struct_blocks.remove(b)
                widget.deleteLater()
                break
        QTimer.singleShot(100, self.main_win.update_preview)

    def add_enum_block(self):
        """Adds a dynamic block for a C enum definition."""
        block = QFrame()
        block.setFrameShape(QFrame.StyledPanel)
        ly = QVBoxLayout(block)
        
        header = QHBoxLayout()
        ne = QLineEdit()
        ne.setPlaceholderText("e.g., enum status_type")
        ne.textChanged.connect(self.main_win.update_preview)
        header.addWidget(QLabel("Enum Name:"))
        header.addWidget(ne)
        
        bd = QPushButton("X")
        bd.setFixedSize(25, 25)
        bd.clicked.connect(lambda: self.remove_enum_block(block))
        header.addWidget(bd)
        ly.addLayout(header)
        
        tb = QTableWidget(0, 2)
        tb.setHorizontalHeaderLabels(["Member", "Description"])
        tb.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tb.setFixedHeight(120)
        tb.itemChanged.connect(self.main_win.update_preview)
        ly.addWidget(tb)
        
        bs = QHBoxLayout()
        ab = QPushButton("Add Item")
        ab.clicked.connect(lambda: self.main_win._add_row(tb, is_enum=True))
        rb = QPushButton("Remove Selected")
        rb.clicked.connect(lambda: self.main_win._remove_row(tb))
        bs.addWidget(ab); bs.addWidget(rb); bs.addStretch()
        ly.addLayout(bs)
        
        self.e_list_layout.insertWidget(self.e_list_layout.count()-1, block)
        block_data = {"widget": block, "name_edit": ne, "table": tb, "btns": [ab, rb, bd]}
        self.enum_blocks.append(block_data)
        self.main_win.apply_styles()
        self.main_win.update_preview()
        return block_data

    def remove_enum_block(self, widget):
        for b in self.enum_blocks[:]:
            if b["widget"] == widget:
                self.enum_blocks.remove(b)
                widget.deleteLater()
                break
        QTimer.singleShot(100, self.main_win.update_preview)

# --- Main Window ---

class APIDocGeneratorWindow(NativeWindowMixin, QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("API Document Generator")
        self.resize(1100, 950)
        self.setup_native_window(title_bar_height=45)
        
        # Core Data
        self.known_types = self._load_known_types()
        self.type_model = QStringListModel(self.known_types)
        self.api_editors = []
        
        # UI
        self._init_ui()
        
        # Theme & Signals
        theme_manager.theme_changed.connect(self.apply_styles)
        theme_manager.set_theme(config_manager.get_theme())
        
        # Initial State
        self.add_api_tab()

    def _load_known_types(self):
        raw = config_manager.get("Data", "known_types", "[]")
        try: return sorted(list(set(json.loads(raw))))
        except: return ["u8", "u16", "u32", "bool", "void *", "enum rtw_phl_status"]

    def _save_known_types(self):
        config_manager.set("Data", "known_types", json.dumps(self.known_types))

    def _init_ui(self):
        self.central = QWidget()
        self.setCentralWidget(self.central)
        self.main_layout = QVBoxLayout(self.central)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        # Custom Title Bar
        self.title_bar = QWidget()
        self.title_bar.setFixedHeight(45)
        t_ly = QHBoxLayout(self.title_bar)
        t_ly.setContentsMargins(15, 0, 0, 0)
        self.title_label = QLabel("API Document Generator")
        self.title_label.setStyleSheet("font-weight: bold;")
        t_ly.addWidget(self.title_label)
        t_ly.addStretch()
        
        self.btn_min = self._create_win_btn("min", self.showMinimized)
        self.btn_max = self._create_win_btn("max", self._toggle_maximize)
        self.btn_close = self._create_win_btn("close", self.close, True)
        t_ly.addWidget(self.btn_min)
        t_ly.addWidget(self.btn_max)
        t_ly.addWidget(self.btn_close)
        self.main_layout.addWidget(self.title_bar)

        content = QWidget()
        self.main_layout.addWidget(content)
        c_ly = QVBoxLayout(content)
        c_ly.setContentsMargins(15, 15, 15, 15)
        c_ly.setSpacing(10)

        # API Manager Toolbar
        m_bar = QHBoxLayout()
        self.btn_add_api = QPushButton("Add New API")
        self.btn_add_api.clicked.connect(self.add_api_tab)
        self.btn_rem_api = QPushButton("Delete Current API")
        self.btn_rem_api.clicked.connect(self.remove_api_tab)
        self.btn_import = QPushButton("Import MD")
        self.btn_import.clicked.connect(self.import_md)
        self.btn_export = QPushButton("Export Interactive HTML")
        self.btn_export.clicked.connect(self.export_html)
        
        m_bar.addWidget(self.btn_add_api)
        m_bar.addWidget(self.btn_rem_api)
        m_bar.addWidget(self.btn_import)
        m_bar.addStretch()
        m_bar.addWidget(self.btn_export)
        c_ly.addLayout(m_bar)

        # Tabbed Editor Area
        self.api_tabs = QTabWidget()
        self.api_tabs.setFixedHeight(450)
        self.api_tabs.currentChanged.connect(self.update_preview)
        c_ly.addWidget(self.api_tabs)

        # Markdown Preview Area
        p_card = QWidget()
        c_ly.addWidget(p_card)
        p_ly = QVBoxLayout(p_card)
        p_ly.setContentsMargins(0, 0, 0, 0)
        
        preview_header = QHBoxLayout()
        preview_header.addWidget(QLabel("Markdown Preview (Final Document Structure):"))
        preview_header.addStretch()
        self.btn_copy = QPushButton("Copy MD")
        self.btn_copy.clicked.connect(self._copy_to_clipboard)
        self.btn_theme = QPushButton("Switch Theme")
        self.btn_theme.clicked.connect(self._toggle_theme)
        preview_header.addWidget(self.btn_copy)
        preview_header.addWidget(self.btn_theme)
        p_ly.addLayout(preview_header)
        
        self.preview_text = QTextEdit()
        self.preview_text.setReadOnly(True)
        self.preview_text.setPlaceholderText("Real-time preview will appear here...")
        p_ly.addWidget(self.preview_text)

    # --- Actions ---

    def add_api_tab(self):
        editor = APIEditorWidget(self)
        self.api_editors.append(editor)
        self.api_tabs.addTab(editor, f"API {len(self.api_editors)}")
        self.api_tabs.setCurrentWidget(editor)
        self.apply_styles()
        self.update_preview()
        return editor

    def remove_api_tab(self):
        idx = self.api_tabs.currentIndex()
        if idx >= 0 and len(self.api_editors) > 1:
            editor = self.api_tabs.widget(idx)
            self.api_editors.remove(editor)
            self.api_tabs.removeTab(idx)
            editor.deleteLater()
            self.update_preview()

    def import_md(self):
        """Robust line-by-line parsing of existing Markdown design files."""
        path, _ = QFileDialog.getOpenFileName(self, "Import Markdown", "", "Markdown Files (*.md)")
        if not path: return
        with open(path, "r", encoding="utf-8") as f: content = f.read()
        
        self.api_tabs.clear()
        self.api_editors = []
        
        # Parse Categories
        cat_map = []
        for cat_m in re.finditer(r'^##\s+(.+)', content, re.MULTILINE):
            cname = cat_m.group(1).strip()
            if "API List" not in cname: cat_map.append((cat_m.start(), cname))

        # Parse APIs
        api_matches = list(re.finditer(r'###\s+(?:\d+\.\s+)?(.+)', content))
        for i, m in enumerate(api_matches):
            api_name = m.group(1).strip()
            start, end = m.end(), api_matches[i+1].start() if i+1 < len(api_matches) else len(content)
            next_h2 = re.search(r'^##\s+', content[start:end], re.MULTILINE)
            if next_h2: end = start + next_h2.start()
            sec_body = content[start:end]
            
            editor = self.add_api_tab()
            editor.name_edit.setText(api_name)
            for cs, cn in reversed(cat_map):
                if cs < m.start(): editor.cat_combo.setCurrentText(cn); break

            # Line-by-line section extractor
            def extract_block(header_kw):
                lines = sec_body.split('\n')
                capturing, block_lines = False, []
                stops = ["PROTOTYPE", "DESCRIPTION", "DESCIPTION", "PARAMETERS", "STRUCTURES AND ENUMS", "SOURCE"]
                for line in lines:
                    stripped = line.strip()
                    if stripped.startswith('*'):
                        h_part = stripped[1:].strip().upper()
                        if any(s == h_part or s in h_part for s in stops):
                            if capturing: break
                            if header_kw.upper() in h_part: capturing = True; continue
                    if capturing: block_lines.append(line)
                return '\n'.join(block_lines).strip()

            # Fill editor fields
            proto_raw = extract_block("Prototype")
            editor.proto_edit.setPlainText(re.sub(r'^```c\s*\n|```\s*$', '', proto_raw, flags=re.MULTILINE).strip())
            
            desc_raw = extract_block("Desc")
            bullets = re.findall(r'^\s*\*\s+(.+)', desc_raw, re.MULTILINE)
            editor.desc_edit.setText("; ".join([b.strip() for b in bullets]) if bullets else desc_raw.strip())
            
            p_raw = extract_block("Parameters")
            for pl in re.findall(r'^\s*\*\s+`(.+?)`\s+-\s+(.+)', p_raw, re.MULTILINE):
                r = editor.param_table.rowCount(); editor.param_table.insertRow(r)
                editor.param_table.setItem(r, 0, QTableWidgetItem(pl[0].strip()))
                editor.param_table.setItem(r, 1, QTableWidgetItem(pl[1].strip()))
            
            editor.source_edit.setText(extract_block("Source").replace("* ", "").strip())
            
            # Sub-blocks (Structs/Enums)
            se_raw = extract_block("Structures and Enums")
            for tm in re.finditer(r'(?:^|\n)\s*\*\s+(struct\s+\w+)[\s\S]+?(\| Member[\s\S]+?)(?=\n\s*\*|$)', "\n"+se_raw):
                blk = editor.add_struct_block(); blk["name_edit"].setText(tm.group(1).strip())
                for row in tm.group(2).strip().split("\n"):
                    if "----" in row or "Member" in row: continue
                    cols = [c.strip().strip("`") for c in row.strip().strip("|").split("|")]
                    if len(cols) >= 3:
                        r=blk["table"].rowCount(); blk["table"].insertRow(r)
                        blk["table"].setItem(r,0,QTableWidgetItem(cols[0]))
                        te=QLineEdit(cols[1]); blk["table"].setCellWidget(r,1,te)
                        blk["table"].setItem(r,2,QTableWidgetItem(cols[2]))
            
            for em in re.finditer(r'(?:^|\n)\s*\*\s+(enum\s+\w+)[\s\S]+?```c\n([\s\S]+?)\n\s*```', "\n"+se_raw):
                blk = editor.add_enum_block(); blk["name_edit"].setText(em.group(1).strip())
                for mb in re.findall(r'(\w+)', em.group(2)):
                    if mb not in ["enum", em.group(1).split()[-1]]:
                        r=blk["table"].rowCount(); blk["table"].insertRow(r)
                        blk["table"].setItem(r,0,QTableWidgetItem(mb))
        self.update_preview()

    def _create_win_btn(self, n, cb, is_c=False):
        b = QPushButton(); b.setFixedSize(45, 45); b.setFlat(True); b.clicked.connect(cb)
        b.setProperty("icon_name", n); b.setObjectName("winBtnClose" if is_c else "winBtn")
        return b

    def _toggle_maximize(self):
        if self.isMaximized(): self.showNormal()
        else: self.showMaximized()
        self.apply_styles()

    def _toggle_theme(self):
        themes = ["nord", "cyber", "ocean", "dracula"]
        new_t = themes[(themes.index(theme_manager.current_theme_name) + 1) % 4]
        theme_manager.set_theme(new_t); config_manager.set_theme(new_t)

    def _copy_to_clipboard(self): 
        QApplication.clipboard().setText(self.preview_text.toPlainText())

    def _add_row(self, table, is_enum=False):
        r = table.rowCount(); table.insertRow(r); table.setItem(r, 0, QTableWidgetItem(""))
        if not is_enum:
            if table.columnCount() == 3: # Structures table (Member, Type, Desc)
                te = QLineEdit(); te.setCompleter(QCompleter(self.type_model))
                te.textChanged.connect(self.update_preview)
                te.editingFinished.connect(lambda: self._check_new_type(te.text()))
                table.setCellWidget(r, 1, te)
                table.setItem(r, 2, QTableWidgetItem(""))
            else: # Parameters table (Name, Desc)
                table.setItem(r, 1, QTableWidgetItem(""))
        else: # Enums table (Member, Desc)
            table.setItem(r, 1, QTableWidgetItem(""))
        self.update_preview()

    def _remove_row(self, table):
        if table.currentRow() >= 0: 
            table.removeRow(table.currentRow())
            self.update_preview()

    def _check_new_type(self, txt):
        if txt and txt not in self.known_types:
            self.known_types.append(txt); self.known_types.sort()
            self.type_model.setStringList(self.known_types); self._save_known_types()

    def _get_table_data(self, table, is_enum=False):
        res = []
        is_pt = (table.columnCount() == 2 and not is_enum)
        for i in range(table.rowCount()):
            it0 = table.item(i, 0); name = it0.text() if it0 else ""
            if is_pt:
                it1 = table.item(i, 1); desc = it1.text() if it1 else ""
                if name: res.append({"name": name, "desc": desc})
            elif not is_enum:
                w = table.cellWidget(i, 1); type_n = w.text() if isinstance(w, QLineEdit) else ""
                it2 = table.item(i, 2); desc = it2.text() if it2 else ""
                if name or type_n: res.append({"name": name, "type": type_n, "desc": desc})
            else:
                it1 = table.item(i, 1); desc = it1.text() if it1 else ""
                if name: res.append({"name": name, "desc": desc})
        return res

    def update_preview(self):
        """Aggregates all API data into a single Markdown document."""
        md = "# New Channel Switch API Definition\n\n## API List\n"
        grouped = {}
        for i, ed in enumerate(self.api_editors):
            name = ed.name_edit.text() or f"API_{i+1}"; cat = ed.cat_combo.currentText()
            self.api_tabs.setTabText(i, name[:15] + "..." if len(name)>15 else name)
            if cat not in grouped: grouped[cat] = []
            grouped[cat].append((i+1, name))
        
        for cat, apis in grouped.items():
            md += f"* {cat}\n"
            for idx, n in apis: md += f"[{n}](#{idx}-{n.lower().replace('_', '-')})\n"
        
        for cat, apis in grouped.items():
            md += f"\n## {cat}\n"
            for idx, n in apis:
                ed = self.api_editors[idx-1]; pr = ed.proto_edit.toPlainText() or "// proto"
                ds = ed.desc_edit.text() or "(No description)"; sc = ed.source_edit.text()
                ps = self._get_table_data(ed.param_table)
                md += f"### {idx}. {n}\n\n* Prototype\n    ```c\n    {pr}\n    ```\n* Desciption\n"
                for bul in ds.split("; "): md += f"    * {bul.strip()}\n"
                md += "* Parameters\n"
                for p in ps: md += f"    * `{p['name']}` - {p['desc']}\n"
                md += "* Structures and Enums\n"
                for b in ed.struct_blocks:
                    bn = b["name_edit"].text() or "Struct"; md += f"    * {bn}\n\n    | Member | Type | Desc. |\n    | ---- | ---- | ---- |\n"
                    for r in self._get_table_data(b["table"]): md += f"    |`{r['name']}`|`{r['type']}`|{r['desc']}|\n"
                    md += "\n"
                for b in ed.enum_blocks:
                    bn = b["name_edit"].text() or "Enum"; md += f"    * {bn}\n    ```c\n    {bn} {{\n"
                    for r in self._get_table_data(b["table"], True): md += f"        {r['name']},\n"
                    md += "    };\n    ```\n\n"
                if sc: md += f"* Source\n    * {sc}\n\n"
        self.preview_text.setPlainText(md)

    def export_html(self):
        """Exports the document to a standalone interactive HTML."""
        path, _ = QFileDialog.getSaveFileName(self, "Export HTML", "", "HTML Files (*.html)")
        if not path: return
        
        main_html = ""
        sidebar_links = ""
        for i, ed in enumerate(self.api_editors):
            n = ed.name_edit.text() or f"API {i+1}"
            sidebar_links += f"<a href='#api{i}'>{i+1}. {n}</a>"
            
            api_html = f"<div class='api-sec' id='api{i}'><h2>{i+1}. {n}</h2><span class='tag'>{ed.cat_combo.currentText()}</span>"
            api_html += f"<h3>Prototype</h3><div class='code-block'>{ed.proto_edit.toPlainText()}</div><h3>Description</h3>"
            for bul in ed.desc_edit.text().split("; "): api_html += f"<p>• {bul.strip()}</p>"
            
            api_html += "<h3>Parameters</h3><ul>"
            for p in self._get_table_data(ed.param_table): api_html += f"<li><code>{p['name']}</code>: {p['desc']}</li>"
            api_html += "</ul><h3>Structures and Enums</h3>"
            
            for b in ed.struct_blocks:
                api_html += f"<h4>{b['name_edit'].text()}</h4><table><thead><tr><th>Member</th><th>Type</th><th>Desc.</th></tr></thead><tbody>"
                for r in self._get_table_data(b["table"]): api_html += f"<tr><td><code>{r['name']}</code></td><td><code>{r['type']}</code></td><td>{r['desc']}</td></tr>"
                api_html += "</tbody></table>"
            
            for b in ed.enum_blocks:
                api_html += f"<h4>{b['name_edit'].text()}</h4><div class='code-block'>enum {b['name_edit'].text()} {{\n" + "".join(["    "+r['name']+",\n" for r in self._get_table_data(b['table'], True)]) + "\n};</div>"
            
            if ed.source_edit.text(): api_html += f"<h3>Source</h3><p>{ed.source_edit.text()}</p>"
            api_html += "</div>"
            main_html += api_html

        full_html = HTML_TEMPLATE.format(sidebar_links=sidebar_links, main_content=main_html)
        with open(path, "w", encoding="utf-8") as f: f.write(full_html)

    def apply_styles(self):
        """Syncs all UI components with the current theme manager colors."""
        bg, fg, acc, br, sc = [theme_manager.get_color(k) for k in ["bg_primary", "fg_primary", "accent", "border", "bg_secondary"]]
        self.apply_mica(dark_mode=theme_manager.current_theme_name != "ocean")
        self.setStyleSheet(f"background-color: {bg}; color: {fg}; font-family: 'Segoe UI';")
        self.title_label.setStyleSheet(f"color: {fg};")
        
        for b, n in [(self.btn_min, "min"), (self.btn_max, "max" if not self.isMaximized() else "restore"), (self.btn_close, "close")]:
            b.setIcon(icon_manager.load_icon(n, fg, 16))
            b.setStyleSheet(f"QPushButton{{border:none;background:transparent;}}QPushButton:hover{{background:{'#e81123' if n=='close' else 'rgba(128,128,128,0.2)'};}}")
        
        input_qss = f"QLineEdit, QTextEdit, QTableWidget {{ background: {sc}; color: {fg}; border: 1px solid {br}; border-radius: 4px; padding: 5px; }}"
        input_qss += f"QHeaderView::section {{ background: {sc}; color: {fg}; border: 1px solid {br}; padding: 4px; }}"
        input_qss += f"QTabWidget::pane {{ border: 1px solid {br}; }} QTabBar::tab {{ background: {bg}; color: {fg}; padding: 8px 15px; border: 1px solid {br}; }} QTabBar::tab:selected {{ background: {sc}; border-bottom: 2px solid {acc}; }}"
        for w in [self.preview_text, self.api_tabs]: w.setStyleSheet(input_qss)
        
        btn_qss = f"QPushButton {{ background: {acc}; color: {theme_manager.get_color('fg_on_accent')}; border-radius: 6px; font-weight: bold; border: none; padding: 5px 15px; }} QPushButton:hover {{ background: {fg}; color: {bg}; }}"
        for b in [self.btn_add_api, self.btn_rem_api, self.btn_import, self.btn_export, self.btn_theme, self.btn_copy]: b.setStyleSheet(btn_qss)
        
        for ed in self.api_editors:
            for w in [ed.name_edit, ed.proto_edit, ed.desc_edit, ed.source_edit, ed.sub_tabs, ed.param_table]: w.setStyleSheet(input_qss)
            for b in [ed.btn_add_p, ed.btn_rem_p, ed.btn_new_s, ed.btn_new_e]: b.setStyleSheet(btn_qss)
            for blk in ed.struct_blocks + ed.enum_blocks:
                blk["name_edit"].setStyleSheet(input_qss); blk["table"].setStyleSheet(input_qss)
                for b in blk["btns"]: b.setStyleSheet(btn_qss)

# --- Execution ---

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Graceful exit timer
    timer = QTimer()
    timer.start(500)
    timer.timeout.connect(lambda: None)
    
    window = APIDocGeneratorWindow()
    window.show()
    
    signal.signal(signal.SIGINT, lambda s, f: window.close())
    sys.exit(app.exec())
