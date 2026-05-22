import sys
import signal
import json
import re
import html
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QPushButton, QLineEdit, QComboBox, QTableWidget, 
    QTableWidgetItem, QTextEdit, QHeaderView, QFileDialog, QCompleter,
    QTabWidget, QScrollArea, QFrame, QTabBar, QSplitter, QMenu, QAbstractItemView,
    QToolTip, QDockWidget
)
from PySide6.QtCore import Qt, QSize, QTimer, QStringListModel, QEvent
from PySide6.QtGui import QTextCursor, QIcon, QAction

from ui.utils.native_window import NativeWindowMixin
from ui.utils.icon_manager import icon_manager
from ui.styles.theme_manager import theme_manager
from core.config_manager import config_manager

# --- Constants & Templates ---

VERSION = "1.1"

# Reliable CDN-based strategy with simple local overrides
HTML_TEMPLATE = """<!DOCTYPE html>
<html lang='en' style='scroll-behavior: smooth;'>
<head>
    <meta charset='UTF-8'>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{doc_title}</title>
    <!-- Use standard CDN for reliability, works online. For offline, we use direct CSS -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github-dark.min.css">
    <style>
        /* Fallback / Local CSS for github-dark theme to ensure offline works */
        pre code.hljs{{display:block;overflow-x:auto;padding:1em}}code.hljs{{padding:3px 5px}}.hljs{{color:#c9d1d9;background:#0d1117}}.hljs-doctag,.hljs-keyword,.hljs-meta .hljs-keyword,.hljs-template-tag,.hljs-template-variable,.hljs-type,.hljs-variable.language_{{color:#ff7b72}}.hljs-title,.hljs-title.class_,.hljs-title.class_.inherited__,.hljs-title.function_{{color:#d2a8ff}}.hljs-attr,.hljs-attribute,.hljs-literal,.hljs-meta,.hljs-number,.hljs-operator,.hljs-selector-attr,.hljs-selector-class,.hljs-selector-id,.hljs-variable{{color:#79c0ff}}.hljs-meta .hljs-string,.hljs-regexp,.hljs-string{{color:#a5d6ff}}.hljs-built_in,.hljs-symbol{{color:#ffa657}}.hljs-code,.hljs-comment,.hljs-formula{{color:#8b949e}}.hljs-name,.hljs-quote,.hljs-selector-pseudo,.hljs-selector-tag{{color:#7ee787}}.hljs-subst{{color:#c9d1d9}}.hljs-section{{color:#1f6feb;font-weight:700}}.hljs-bullet{{color:#f2cc60}}.hljs-emphasis{{color:#c9d1d9;font-style:italic}}.hljs-strong{{color:#c9d1d9;font-weight:700}}.hljs-addition{{color:#aff5b4;background-color:#033a16}}.hljs-deletion{{color:#ffdcd7;background-color:#67060c}}

        body {{ font-family: 'Segoe UI', system-ui, sans-serif; margin: 0; display: flex; background: #f8fafc; color: #334155; line-height: 1.6; overflow-x: hidden; }}
        #sidebar {{ width: 300px; min-width: 150px; max-width: 500px; background: #1e293b; color: white; height: 100vh; position: fixed; padding: 30px 0; box-sizing: border-box; overflow-y: auto; z-index: 10; display: flex; flex-direction: column; }}
        #resizer {{ width: 4px; cursor: col-resize; background: transparent; position: fixed; left: 300px; top: 0; bottom: 0; z-index: 20; transition: 0.2s; }}
        #resizer:hover, .resizing #resizer {{ background: #3182ce; width: 6px; }}
        #sidebar h3 {{ font-size: 1.2rem; margin: 0 20px 20px 20px; border-bottom: 1px solid #334155; padding-bottom: 10px; color: #f1f5f9; white-space: nowrap; overflow: hidden; }}

        #searchInput {{ background: #334155; border: 1px solid #475569; border-radius: 6px; color: white; padding: 10px 12px; margin: 0 20px 20px 20px; outline: none; transition: border-color 0.2s; }}
        #searchInput:focus {{ border-color: #3182ce; }}

        #sidebar-links {{ flex: 1; overflow-y: auto; padding: 0 15px; }}
        #sidebar a {{ display: block; color: #94a3b8; text-decoration: none; padding: 8px 12px; border-radius: 6px; margin-bottom: 5px; transition: color 0.2s, background 0.2s; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
        #sidebar a:hover {{ background: rgba(255,255,255,0.1); color: white; }}
        #sidebar a.active {{ background: #3182ce; color: white; font-weight: 600; }}

        #content {{ margin-left: 300px; padding: 60px 80px; flex: 1; min-width: 0; background: white; min-height: 100vh; }}
        #doc-header {{ margin-bottom: 60px; border-bottom: 3px solid #3182ce; padding-bottom: 20px; }}
        #doc-header h1 {{ font-size: 2.5rem; color: #0f172a; margin: 0; }}

        .api-sec {{ margin-bottom: 80px; border-bottom: 2px solid #f1f5f9; padding-bottom: 40px; }}
        h2 {{ font-size: 2rem; color: #0f172a; border-left: 6px solid #3182ce; padding-left: 20px; margin-bottom: 30px; }}
        h3 {{ font-size: 1.4rem; color: #3182ce; margin-top: 40px; border-bottom: 1px solid #eee; padding-bottom: 5px; }}
        h4 {{ font-size: 1.1rem; color: #2d3748; margin-top: 25px; }}

        /* Highlighting container */
        .code-block {{ margin: 15px 0; border-radius: 8px; overflow: hidden; border: 1px solid #1e293b; background: #0d1117; position: relative; }}
        .code-block pre {{ margin: 0 !important; padding: 0 !important; }}
        .code-block code {{ font-family: 'Consolas', monospace !important; font-size: 0.95rem !important; padding: 20px !important; }}

        .copy-btn {{ position: absolute; top: 10px; right: 10px; background: rgba(255,255,255,0.1); color: #94a3b8; border: 1px solid #334155; border-radius: 4px; padding: 4px 8px; font-size: 0.75rem; cursor: pointer; transition: all 0.2s; opacity: 0; }}
        .code-block:hover .copy-btn {{ opacity: 1; }}
        .copy-btn:hover {{ background: #3182ce; color: white; border-color: #3182ce; }}

        table {{ border-collapse: collapse; width: 100%; margin: 25px 0; border-radius: 8px; overflow: hidden; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); }}
        th, td {{ padding: 14px 18px; text-align: left; border-bottom: 1px solid #e2e8f0; }}
        th {{ background-color: #f8fafc; font-weight: 600; color: #475569; text-transform: uppercase; font-size: 0.85rem; }}
        tr:hover {{ background-color: #f0f9ff; transition: 0.2s; cursor: default; }}
        .tag {{ display: inline-block; background: #ebf8ff; color: #2c5282; padding: 4px 10px; border-radius: 5px; font-size: 0.85rem; font-weight: 600; margin-bottom: 15px; }}
        ul {{ padding-left: 25px; }}
        li {{ margin-bottom: 8px; }}

        #backToTop {{ position: fixed; bottom: 30px; right: 30px; background: #3182ce; color: white; width: 45px; height: 45px; border-radius: 50%; border: none; font-size: 1.2rem; cursor: pointer; display: none; align-items: center; justify-content: center; box-shadow: 0 4px 12px rgba(0,0,0,0.15); z-index: 100; transition: transform 0.2s, background 0.2s; }}
        #backToTop:hover {{ transform: translateY(-3px); background: #2b6cb0; }}

        /* Restore inline code style specifically for tables and text */
        td code, p > code, li > code {{
            background: #f1f5f9;
            color: #e53e3e;
            padding: 2px 5px;
            border-radius: 4px;
            font-family: 'Consolas', monospace;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div id='sidebar'>
        <h3>API List</h3>
        <input type="text" id="searchInput" placeholder="Search API...">
        <div id="sidebar-links">
            {sidebar_links}
        </div>
    </div>
    <div id="resizer"></div>
    <div id='content'>
        <div id="doc-header">
            <h1>{doc_title}</h1>
        </div>
        {main_content}
    </div>
    <button id="backToTop" title="Back to Top">↑</button>

    <!-- Highlight.js Loading -->
    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/c.min.js"></script>
    <script>
        /* Fallback for offline: if hljs fails to load from CDN, it won't crash the UI scripts */
        if (typeof hljs !== 'undefined') {{
            hljs.configure({{ languages: ['c'] }});
            hljs.highlightAll();
        }}

        const sidebar = document.getElementById('sidebar');
        const resizer = document.getElementById('resizer');
        const content = document.getElementById('content');
        let isResizing = false;

        resizer.addEventListener('mousedown', (e) => {{
            isResizing = true;
            document.body.classList.add('resizing');
            document.addEventListener('mousemove', handleMouseMove);
            document.addEventListener('mouseup', () => {{
                isResizing = false;
                document.body.classList.remove('resizing');
                document.removeEventListener('mousemove', handleMouseMove);
            }});
        }});

        function handleMouseMove(e) {{
            if (!isResizing) return;
            let newWidth = e.clientX;
            if (newWidth < 150) newWidth = 150;
            if (newWidth > 500) newWidth = 500;

            sidebar.style.width = newWidth + 'px';
            resizer.style.left = newWidth + 'px';
            content.style.marginLeft = newWidth + 'px';
        }}

        // Search Filtering
        const searchInput = document.getElementById('searchInput');
        const links = document.querySelectorAll('#sidebar-links a');
        searchInput.addEventListener('input', (e) => {{
            const val = e.target.value.toLowerCase();
            links.forEach(link => {{
                const text = link.textContent.toLowerCase();
                link.style.display = text.includes(val) ? 'block' : 'none';
            }});
        }});

        // Copy Code Buttons
        document.querySelectorAll('.code-block').forEach(block => {{
            const btn = document.createElement('button');
            btn.className = 'copy-btn';
            btn.innerText = 'Copy';
            block.appendChild(btn);

            btn.addEventListener('click', () => {{
                const code = block.querySelector('code').innerText;
                navigator.clipboard.writeText(code).then(() => {{
                    btn.innerText = 'Copied!';
                    setTimeout(() => {{ btn.innerText = 'Copy'; }}, 2000);
                }});
            }});
        }});

        // Scrollspy
        const sections = document.querySelectorAll('.api-sec');
        const navLinks = document.querySelectorAll('#sidebar-links a');
        const observerOptions = {{
            root: null,
            rootMargin: '0px 0px -80% 0px',
            threshold: 0
        }};

        const observer = new IntersectionObserver((entries) => {{
            entries.forEach(entry => {{
                if (entry.isIntersecting) {{
                    const id = entry.target.getAttribute('id');
                    navLinks.forEach(link => {{
                        link.classList.toggle('active', link.getAttribute('href') === '#' + id);
                    }});
                }}
            }});
        }}, observerOptions);

        sections.forEach(sec => observer.observe(sec));

        // Back to Top
        const topBtn = document.getElementById('backToTop');
        window.addEventListener('scroll', () => {{
            if (window.scrollY > 500) {{
                topBtn.style.display = 'flex';
            }} else {{
                topBtn.style.display = 'none';
            }}
        }});
        topBtn.addEventListener('click', () => {{
            window.scrollTo({{ top: 0, behavior: 'smooth' }});
        }});
    </script>
</body>
</html>"""

class ModernTableWidget(QTableWidget):
    """A enhanced QTableWidget with context menu and smart behavior."""
    def __init__(self, rows, cols, parent_win=None, table_type="param"):
        super().__init__(rows, cols)
        self.main_win = parent_win
        self.table_type = table_type # "param", "struct", "enum"
        self._init_behavior()

    def _init_behavior(self):
        # Disable unstable Drag and Drop that conflicts with cellWidgets
        self.setDragEnabled(False)
        self.setAcceptDrops(False)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        
        # Style and Headers
        self.horizontalHeader().setStretchLastSection(True)
        self.verticalHeader().setVisible(False)
        self.setShowGrid(False)
        self.setAlternatingRowColors(True)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)
        
        # Auto-height adjustment
        self.model().rowsInserted.connect(self.adjust_height_dynamic)
        self.model().rowsRemoved.connect(self.adjust_height_dynamic)
        self.itemChanged.connect(self._update_item_tooltip)
        QTimer.singleShot(100, self.adjust_height_dynamic)

    def _update_item_tooltip(self, item):
        if item and item.text():
            item.setToolTip(item.text())

    def viewportEvent(self, event):
        if event.type() == QEvent.ToolTip:
            idx = self.indexAt(event.pos())
            if idx.isValid():
                # For columns with cellWidgets (like QLineEdit), we let the widget handle its own tooltip
                # to avoid focus/event conflicts. Only show tooltip for regular items.
                w = self.cellWidget(idx.row(), idx.column())
                if w: return super().viewportEvent(event)
                
                item = self.item(idx.row(), idx.column())
                if item and (text := item.text()):
                    QToolTip.showText(event.globalPos(), text, self.viewport())
                    return True
        return super().viewportEvent(event)

    def adjust_height_dynamic(self):
        row_count = self.rowCount()
        header_h = self.horizontalHeader().height() if self.horizontalHeader().isVisible() else 0
        if header_h <= 0: header_h = 35
        row_h = self.rowHeight(0) if row_count > 0 else 38
        if row_h < 38: 
            row_h = 38
            for r in range(row_count): self.setRowHeight(r, 38)
        total_h = header_h + (row_count * row_h) + 15
        self.setFixedHeight(min(max(total_h, 100), 500))

    def _show_context_menu(self, pos):
        menu = QMenu(self)
        idx = self.indexAt(pos)
        curr_row = idx.row() if idx.isValid() else -1

        act_add_above = QAction("Insert Row Above", self)
        act_add_above.triggered.connect(lambda: self.add_row(curr_row if curr_row >= 0 else self.rowCount()))
        
        act_add_below = QAction("Insert Row Below", self)
        act_add_below.triggered.connect(lambda: self.add_row(curr_row + 1 if curr_row >= 0 else self.rowCount()))
        
        act_remove = QAction("Remove Selected Row", self)
        act_remove.triggered.connect(lambda: self.remove_row(curr_row))
        act_remove.setEnabled(curr_row >= 0)

        act_move_up = QAction("Move Up", self)
        act_move_up.triggered.connect(lambda: self._move_row_manual(curr_row, -1))
        act_move_up.setEnabled(curr_row > 0)

        act_move_down = QAction("Move Down", self)
        act_move_down.triggered.connect(lambda: self._move_row_manual(curr_row, 1))
        act_move_down.setEnabled(curr_row >= 0 and curr_row < self.rowCount() - 1)

        menu.addAction(act_add_above)
        menu.addAction(act_add_below)
        menu.addSeparator()
        menu.addAction(act_move_up)
        menu.addAction(act_move_down)
        menu.addSeparator()
        menu.addAction(act_remove)
        menu.exec(self.viewport().mapToGlobal(pos))

    def _move_row_manual(self, row, delta):
        target = row + delta
        if 0 <= target < self.rowCount():
            self.model().blockSignals(True)
            self.blockSignals(True)
            try:
                # Store data and widgets
                row_items = []
                for c in range(self.columnCount()):
                    it = self.takeItem(row, c)
                    w = self.cellWidget(row, c)
                    if w: w.setParent(self)
                    row_items.append((it, w))
                
                self.removeRow(row)
                self.insertRow(target)
                for c, (it, w) in enumerate(row_items):
                    if it: self.setItem(target, c, it)
                    if w: self.setCellWidget(target, c, w)
                
                self.setCurrentCell(target, 0)
            finally:
                self.model().blockSignals(False)
                self.blockSignals(False)
            
            if self.main_win: self.main_win.update_preview()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Delete:
            curr = self.currentRow()
            if curr >= 0: self.remove_row(curr)
        elif event.key() == Qt.Key_Tab:
            if self.rowCount() > 0 and self.currentRow() == self.rowCount() - 1 and self.currentColumn() == self.columnCount() - 1:
                self.add_row(self.rowCount())
                self.setCurrentCell(self.rowCount() - 1, 0)
                return
        elif event.modifiers() & Qt.ControlModifier:
            if event.key() == Qt.Key_Up:
                curr = self.currentRow()
                if curr > 0: self._move_row_manual(curr, -1)
                return
            elif event.key() == Qt.Key_Down:
                curr = self.currentRow()
                if curr >= 0 and curr < self.rowCount() - 1: self._move_row_manual(curr, 1)
                return
        super().keyPressEvent(event)

    def add_row(self, row=-1, silent=False):
        if row < 0: row = self.rowCount()
        was_blocked = self.blockSignals(True)
        self.insertRow(row)
        self.setup_row(row)
        self.blockSignals(was_blocked)
        if not silent and self.main_win: self.main_win.update_preview()
        self.setCurrentCell(row, 0)

    def setup_row(self, row):
        """Initializes widgets and items for a newly inserted row."""
        self.setItem(row, 0, QTableWidgetItem(""))
        is_enum = (self.table_type == "enum")
        if not is_enum:
            if self.columnCount() == 3: # Struct
                if self.main_win:
                    te = QLineEdit()
                    te.setProperty("persistent", True)
                    te.setMinimumWidth(100)
                    te.textChanged.connect(lambda t, w=te: w.setToolTip(t))
                    
                    comp = QCompleter(self.main_win.type_model)
                    comp.setCaseSensitivity(Qt.CaseInsensitive)
                    comp.setCompletionMode(QCompleter.PopupCompletion)
                    te.setCompleter(comp)
                    te.textChanged.connect(self.main_win.update_preview)
                    te.editingFinished.connect(lambda t=te: self.main_win._check_new_type(t.text()))
                    self.setCellWidget(row, 1, te)
                self.setItem(row, 2, QTableWidgetItem(""))
            else: # Param
                self.setItem(row, 1, QTableWidgetItem(""))
        else: # Enum
            self.setItem(row, 1, QTableWidgetItem(""))

    def remove_row(self, row=-1):
        if row < 0: row = self.currentRow()
        if row >= 0 and row < self.rowCount():
            self.removeRow(row)
            self.setCurrentCell(-1, -1)
            if self.main_win: self.main_win.update_preview()

# --- Widgets ---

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

# --- Preview Window ---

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

# --- Main Window ---

class APIDocGeneratorWindow(NativeWindowMixin, QMainWindow):
    def __init__(self):
        super().__init__()
        self.preview_rendered = False
        self.setWindowTitle(f"API Document Generator v{VERSION}")
        self.resize(1000, 950)
        self.setup_native_window(title_bar_height=45)
        self.known_types = self._load_known_types(); self.type_model = QStringListModel(self.known_types); self.api_editors = []
        self._init_ui()
        theme_manager.theme_changed.connect(self.apply_styles)
        theme_manager.set_theme(config_manager.get_theme())
        self.add_api_tab()

    def _load_known_types(self):
        raw = config_manager.get("Data", "known_types", "[]")
        try: return sorted(list(set(json.loads(raw))))
        except: return ["u8", "u16", "u32", "bool", "void *", "enum rtw_phl_status"]

    def _save_known_types(self): config_manager.set("Data", "known_types", json.dumps(self.known_types))

    def _init_ui(self):
        self.central = QWidget(); self.central.setObjectName("centralWidget"); self.central.setAttribute(Qt.WA_StyledBackground)
        self.setCentralWidget(self.central); self.main_layout = QVBoxLayout(self.central); self.main_layout.setContentsMargins(0, 0, 0, 0); self.main_layout.setSpacing(0)
        
        self.title_bar = QWidget(); self.title_bar.setFixedHeight(45); t_ly = QHBoxLayout(self.title_bar); t_ly.setContentsMargins(15, 0, 0, 0)
        self.title_label = QLabel(f"API Document Generator v{VERSION}"); self.title_label.setStyleSheet("font-weight: bold;")
        t_ly.addWidget(self.title_label); t_ly.addStretch()
        self.btn_min = self._create_win_btn("min", self.showMinimized); self.btn_max = self._create_win_btn("max", self._toggle_maximize); self.btn_close = self._create_win_btn("close", self.close, True)
        t_ly.addWidget(self.btn_min); t_ly.addWidget(self.btn_max); t_ly.addWidget(self.btn_close); self.main_layout.addWidget(self.title_bar)

        # Side Rail for Navigation
        self.rail = QFrame(); self.rail.setFixedWidth(65); r_ly = QVBoxLayout(self.rail); r_ly.setContentsMargins(8, 15, 8, 15); r_ly.setSpacing(15); r_ly.setAlignment(Qt.AlignTop)
        
        self.btn_import = self._create_nav_btn("import", "Import Markdown", self.import_md)
        self.btn_export = self._create_nav_btn("export", "Export HTML", self.export_html)
        self.btn_preview = self._create_nav_btn("play", "Toggle Preview Dock", self._toggle_preview_visibility)
        self.btn_theme = self._create_nav_btn("settings", "Switch Theme", self._toggle_theme)
        
        r_ly.addWidget(self.btn_import); r_ly.addWidget(self.btn_export); r_ly.addWidget(self.btn_preview)
        r_ly.addStretch()
        r_ly.addWidget(self.btn_theme)

        # Main Workspace
        workspace = QWidget(); w_ly = QHBoxLayout(workspace); w_ly.setContentsMargins(0, 0, 0, 0); w_ly.setSpacing(0)
        w_ly.addWidget(self.rail)
        
        content = QWidget(); w_ly.addWidget(content); c_ly = QVBoxLayout(content); c_ly.setContentsMargins(15, 15, 15, 15); c_ly.setSpacing(10)
        
        # Doc Title Row
        title_row = QHBoxLayout()
        title_row.addWidget(QLabel("Document Title:"))
        self.doc_title_edit = QLineEdit("API Documentation")
        self.doc_title_edit.textChanged.connect(self.update_preview)
        title_row.addWidget(self.doc_title_edit)
        c_ly.addLayout(title_row)
        
        self.main_layout.addWidget(workspace)

        # Body with Splitter
        self.api_tabs = QTabWidget()
        self.api_tabs.setMovable(True)
        self.api_tabs.tabBar().tabMoved.connect(self._on_tab_moved)
        self.api_tabs.setTabsClosable(True)
        self.api_tabs.tabCloseRequested.connect(self.remove_api_tab)
        self.api_tabs.tabBar().tabBarClicked.connect(self._on_tab_bar_clicked)
        self.api_tabs.currentChanged.connect(self._on_tab_current_changed)
        
        self.splitter = QSplitter(Qt.Horizontal); self.splitter.addWidget(self.api_tabs)
        
        self.p_card = QWidget(); self.p_ly = QVBoxLayout(self.p_card); self.p_ly.setContentsMargins(0, 0, 0, 0)
        ph = QHBoxLayout(); ph.addWidget(QLabel("Markdown Preview:")); ph.addStretch()
        self.btn_mode = QPushButton("Show Rendered"); self.btn_mode.clicked.connect(self._toggle_preview_mode)
        self.btn_copy = QPushButton("Copy MD"); self.btn_copy.clicked.connect(self._copy_to_clipboard)
        self.btn_pop = QPushButton("Pop-out"); self.btn_pop.clicked.connect(self.detach_preview)
        ph.addWidget(self.btn_mode); ph.addWidget(self.btn_copy); ph.addWidget(self.btn_pop); self.p_ly.addLayout(ph)
        
        self.preview_text = QTextEdit(); self.preview_text.setReadOnly(True)
        self.p_ly.addWidget(self.preview_text)
        self.splitter.addWidget(self.p_card)
        self.splitter.setSizes([450, 550]); c_ly.addWidget(self.splitter)
        
        self.floating_preview = None

        # Status Bar
        self.status_bar = QWidget(); self.status_bar.setFixedHeight(28); s_ly = QHBoxLayout(self.status_bar); s_ly.setContentsMargins(12, 0, 12, 0)
        self.status_label = QLabel("Ready"); self.status_label.setStyleSheet("font-size: 11px;")
        s_ly.addWidget(self.status_label); s_ly.addStretch()
        self.main_layout.addWidget(self.status_bar)
        self.setAcceptDrops(True)

    def _create_nav_btn(self, icon_name, tooltip, cb):
        b = QPushButton(); b.setFixedSize(48, 48); b.setToolTip(tooltip); b.clicked.connect(cb); b.setProperty("icon_name", icon_name); b.setObjectName("navBtn"); return b

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls(): e.accept()
        else: e.ignore()

    def dropEvent(self, e):
        files = [u.toLocalFile() for u in e.mimeData().urls()]
        if files and files[0].lower().endswith(".md"): self.import_md(files[0])

    def _on_tab_bar_clicked(self, index):
        if index >= 0 and self.api_tabs.tabText(index) == "+":
            self.add_api_tab()

    def _on_tab_current_changed(self, index):
        if index >= 0 and self.api_tabs.tabText(index) == "+":
            # Bounce back if '+' tab is selected via scrolling/deletion
            self.api_tabs.setCurrentIndex(index - 1)
        else:
            self.update_preview()

    def _on_tab_moved(self, from_idx, to_idx):
        # Update the api_editors list order
        # Since we have a '+' tab at the end, we need to be careful
        plus_idx = -1
        for i in range(self.api_tabs.count()):
            if self.api_tabs.tabText(i) == "+":
                plus_idx = i; break
        
        # If '+' tab was moved, or something moved to/past '+', we might need to fix it
        # But setMovable(True) allows moving any tab. 
        # For simplicity, we just rebuild the api_editors list from the current tab widgets
        new_editors = []
        for i in range(self.api_tabs.count()):
            w = self.api_tabs.widget(i)
            if isinstance(w, APIEditorWidget):
                new_editors.append(w)
        self.api_editors = new_editors
        
        # If the '+' tab is not at the end, move it back
        if plus_idx != -1 and plus_idx != self.api_tabs.count() - 1:
            # Find it again to be sure
            for i in range(self.api_tabs.count()):
                if self.api_tabs.tabText(i) == "+":
                    w_plus = self.api_tabs.widget(i)
                    self.api_tabs.tabBar().blockSignals(True)
                    self.api_tabs.removeTab(i)
                    self.api_tabs.addTab(w_plus, "+")
                    self.api_tabs.setTabToolTip(self.api_tabs.count()-1, "Add New API Entry")
                    self.api_tabs.tabBar().setTabButton(self.api_tabs.count()-1, QTabBar.RightSide, None)
                    self.api_tabs.tabBar().blockSignals(False)
                    break

        self.update_preview()

    def add_api_tab(self):
        editor = APIEditorWidget(self)
        self.api_editors.append(editor)
        
        plus_idx = -1
        for i in range(self.api_tabs.count()):
            if self.api_tabs.tabText(i) == "+":
                plus_idx = i; break
        
        if plus_idx != -1:
            idx = self.api_tabs.insertTab(plus_idx, editor, f"API {len(self.api_editors)}")
        else:
            idx = self.api_tabs.addTab(editor, f"API {len(self.api_editors)}")
            self.api_tabs.addTab(QWidget(), "+")
            self.api_tabs.setTabToolTip(self.api_tabs.count()-1, "Add New API Entry")
            self.api_tabs.tabBar().setTabButton(self.api_tabs.count()-1, QTabBar.RightSide, None)
            
        self.api_tabs.setCurrentIndex(idx)
        self.apply_styles(); self.update_preview()
        return editor

    def remove_api_tab(self, index=-1):
        if index == -1: index = self.api_tabs.currentIndex()
        if index < 0 or self.api_tabs.tabText(index) == "+": return
        
        if len(self.api_editors) > 1:
            editor = self.api_tabs.widget(index)
            if editor in self.api_editors:
                self.api_editors.remove(editor)
            self.api_tabs.removeTab(index)
            editor.deleteLater() # Ensure widget is actually destroyed
            # currentChanged will trigger and bounce away from '+' if necessary
        else:
            self.status_label.setText("At least one API entry is required.")

    def import_md(self, path=None):
        if not path:
            path, _ = QFileDialog.getOpenFileName(self, "Import Markdown", "", "Markdown Files (*.md)")
        if not path: return
        with open(path, "r", encoding="utf-8") as f: content = f.read()
        
        # Extract Document Title (H1)
        h1_match = re.search(r'^#\s+(.+)', content, re.MULTILINE)
        if h1_match:
            self.doc_title_edit.setText(h1_match.group(1).strip())
            
        # Clear existing APIs (keeping '+' tab if present)
        for i in range(self.api_tabs.count() - 1, -1, -1):
            if self.api_tabs.tabText(i) != "+":
                w = self.api_tabs.widget(i); self.api_tabs.removeTab(i); w.deleteLater()
        self.api_editors = []
        
        cat_map = []
        for cat_m in re.finditer(r'^##\s+(.+)', content, re.MULTILINE):
            cname = cat_m.group(1).strip()
            if "API List" not in cname: cat_map.append((cat_m.start(), cname))
        api_matches = list(re.finditer(r'###\s+(?:\d+\.\s+)?(.+)', content))
        for i, m in enumerate(api_matches):
            api_name = m.group(1).strip(); start, end = m.end(), api_matches[i+1].start() if i+1 < len(api_matches) else len(content)
            next_h2 = re.search(r'^##\s+', content[start:end], re.MULTILINE)
            if next_h2: end = start + next_h2.start()
            sec_body = content[start:end]; editor = self.add_api_tab(); editor.name_edit.setText(api_name)
            for cs, cn in reversed(cat_map):
                if cs < m.start(): editor.cat_combo.setCurrentText(cn); break
            def extract_block(header_kw):
                lines = sec_body.split('\n'); capturing, block_lines = False, []
                stops = ["PROTOTYPE", "DESCRIPTION", "DESCIPTION", "PARAMETERS", "STRUCTURES AND ENUMS", "SOURCE"]
                for line in lines:
                    stripped = line.strip()
                    if stripped.startswith('*'):
                        h_part = stripped[1:].strip().upper()
                        if any(s == h_part or s in h_part for s in stops):
                            if capturing: break
                            if header_kw.upper() in h_part: capturing = True; continue
                    if capturing: block_lines.append(line)
                
                # Dedent: remove common leading whitespace
                raw_text = '\n'.join(block_lines).strip('\n')
                if not raw_text: return ""
                content_lines = raw_text.split('\n')
                # Find minimum indentation among non-empty lines
                min_indent = 999
                for l in content_lines:
                    if l.strip():
                        indent = len(l) - len(l.lstrip())
                        if indent < min_indent: min_indent = indent
                if min_indent == 999: min_indent = 0
                return '\n'.join(l[min_indent:] if len(l) >= min_indent else l.lstrip() for l in content_lines).strip()

            editor.proto_edit.setPlainText(re.sub(r'^```c\s*\n|```\s*$', '', extract_block("Prototype"), flags=re.MULTILINE).strip())
            desc_text = extract_block("Desc"); bullets = re.findall(r'^[ \t]*\*[ \t]+(.*)', desc_text, re.MULTILINE)
            editor.desc_edit.setText("; ".join([b.strip() for b in bullets]) if bullets else desc_text.strip())
            p_raw = extract_block("Parameters")
            for pl in re.findall(r'^[ \t]*\*[ \t]+`(.+?)`[ \t]*-[ \t]*(.*)', p_raw, re.MULTILINE):
                r = editor.param_table.rowCount(); editor.param_table.add_row(r, silent=True)
                editor.param_table.item(r, 0).setText(pl[0].strip())
                editor.param_table.item(r, 1).setText(pl[1].strip())
            editor.source_edit.setText(extract_block("Source").replace("* ", "").strip())
            se_raw = extract_block("Structures and Enums")
            for tm in re.finditer(r'(?:^|\n)\s*\*\s+(struct\s+\w+)[\s\S]+?(\| Member[\s\S]+?)(?=\n\s*\*|$)', "\n"+se_raw):
                blk = editor.add_struct_block(); blk["name_edit"].setText(tm.group(1).strip())
                for row in tm.group(2).strip().split("\n"):
                    if "----" in row or "Member" in row: continue
                    cols = [c.strip().strip("`") for c in row.strip().strip("|").split("|")]
                    if len(cols) >= 3:
                        r=blk["table"].rowCount(); blk["table"].add_row(r, silent=True)
                        blk["table"].item(r, 0).setText(cols[0])
                        w = blk["table"].cellWidget(r, 1)
                        if isinstance(w, QLineEdit): w.setText(cols[1])
                        blk["table"].item(r, 2).setText(cols[2])
            for em in re.finditer(r'(?:^|\n)\s*\*\s+(enum\s+\w+)[\s\S]+?```c\n([\s\S]+?)\n\s*```', "\n"+se_raw):
                blk = editor.add_enum_block(); blk["name_edit"].setText(em.group(1).strip())
                for mb_line in em.group(2).strip().split('\n'):
                    mb_match = re.search(r'(\w+)(?:\s*=\s*(.+))?,?', mb_line.strip())
                    if mb_match:
                        m_name, m_val = mb_match.group(1), mb_match.group(2)
                        if m_name not in ["enum", em.group(1).split()[-1]]:
                            r=blk["table"].rowCount(); blk["table"].add_row(r, silent=True)
                            blk["table"].item(r, 0).setText(m_name)
                            if m_val: blk["table"].item(r, 1).setText(m_val.strip().rstrip(','))
        self.update_preview()

    def _create_win_btn(self, n, cb, is_c=False):
        b = QPushButton(); b.setFixedSize(45, 45); b.setFlat(True); b.clicked.connect(cb); b.setProperty("icon_name", n); b.setObjectName("winBtnClose" if is_c else "winBtn"); return b

    def _toggle_maximize(self):
        if self.isMaximized(): self.showNormal()
        else: self.showMaximized()
        self.apply_styles()

    def _toggle_theme(self):
        themes = ["nord", "cyber", "ocean", "dracula"]
        new_t = themes[(themes.index(theme_manager.current_theme_name) + 1) % 4]
        theme_manager.set_theme(new_t); config_manager.set_theme(new_t)

    def _toggle_preview_mode(self):
        self.preview_rendered = not self.preview_rendered
        btn_text = "Show Source" if self.preview_rendered else "Show Rendered"
        self.btn_mode.setText(btn_text)
        if self.floating_preview:
            self.floating_preview.btn_mode.setText(btn_text)
            self.floating_preview.apply_styles()
        self.apply_styles()
        self.update_preview()

    def _toggle_preview_visibility(self):
        if self.floating_preview:
            if self.floating_preview.isVisible(): self.floating_preview.hide()
            else: self.floating_preview.show()
        else:
            self.p_card.setVisible(not self.p_card.isVisible())

    def detach_preview(self):
        if self.floating_preview: return
        self.floating_preview = PreviewWindow(self)
        self.floating_preview.btn_mode.clicked.connect(self._toggle_preview_mode)
        self.floating_preview.btn_copy.clicked.connect(self._copy_to_clipboard)
        self.floating_preview.btn_back.clicked.connect(self.attach_preview)
        
        # Sync content
        self.floating_preview.preview_text.setHtml(self.preview_text.toHtml())
        self.p_card.hide()
        self.floating_preview.show()
        self.status_label.setText("Preview detached to floating window")

    def attach_preview(self):
        if not self.floating_preview: return
        self.floating_preview.hide()
        self.floating_preview.deleteLater()
        self.floating_preview = None
        self.p_card.show()
        self.update_preview()
        self.status_label.setText("Preview attached back to main window")

    def _copy_to_clipboard(self): 
        content = getattr(self, "last_md", self.preview_text.toPlainText())
        QApplication.clipboard().setText(content)
        self.status_label.setText("Markdown copied to clipboard!")

    def _check_new_type(self, txt):
        if txt and txt not in self.known_types: self.known_types.append(txt); self.known_types.sort(); self.type_model.setStringList(self.known_types); self._save_known_types()

    def _get_table_data(self, table, is_enum=False):
        res = []
        is_pt = (table.columnCount() == 2 and not is_enum)
        for i in range(table.rowCount()):
            it0 = table.item(i, 0); name = it0.text() if it0 else ""
            if is_pt:
                it1 = table.item(i, 1); desc = it1.text() if it1 else ""; 
                if name: res.append({"name": name, "desc": desc})
            elif not is_enum:
                w = table.cellWidget(i, 1); tn = w.text() if isinstance(w, QLineEdit) else ""; it2 = table.item(i, 2); d = it2.text() if it2 else ""; 
                if name or tn: res.append({"name": name, "type": tn, "desc": d})
            else:
                it1 = table.item(i, 1); val = it1.text() if it1 else ""; 
                if name: res.append({"name": name, "value": val})
        return res

    def update_preview(self):
        def indent_block(text, spaces=4):
            if not text: return ""
            return "\n".join(" " * spaces + line for line in text.split("\n"))

        def align_table(headers, rows, indent=4):
            if not rows: return ""
            widths = [len(h) for h in headers]
            for r in rows:
                for i, v in enumerate(r): widths[i] = max(widths[i], len(str(v)))
            sp = " " * indent
            res = f"{sp}| " + " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers)) + " |\n"
            res += f"{sp}| " + " | ".join("-" * widths[i] for i in range(len(headers))) + " |\n"
            for r in rows:
                res += f"{sp}| " + " | ".join(str(v).ljust(widths[i]) for i, v in enumerate(r)) + " |\n"
            return res

        # Dynamic Type Completion Update
        current_types = set(self.known_types)
        for ed in self.api_editors:
            for b in ed.struct_blocks:
                if (n := b["name_edit"].text().strip()): current_types.add(n)
            for b in ed.enum_blocks:
                if (n := b["name_edit"].text().strip()): current_types.add(n)
        if len(current_types) > self.type_model.rowCount():
            self.type_model.setStringList(sorted(list(current_types)))

        doc_title = self.doc_title_edit.text() or "API Definition"
        md = f"# {doc_title}\n\n## API List\n"; grouped = {}
        for i, ed in enumerate(self.api_editors):
            n = ed.name_edit.text() or f"API_{i+1}"; c = ed.cat_combo.currentText()
            self.api_tabs.setTabText(i, n[:15] + "..." if len(n)>15 else n)
            self.api_tabs.setTabToolTip(i, n)
            if c not in grouped: grouped[c] = []
            grouped[c].append((i+1, n))
        
        for c, apis in grouped.items():
            md += f"* {c}\n"
            for idx, n in apis: md += f"[{n}](#{idx}-{n.replace(' ', '-')})\n"
        
        for c, apis in grouped.items():
            md += f"\n## {cat if (cat := c) else 'General'}\n"
            for idx, n in apis:
                ed = self.api_editors[idx-1]
                pr = ed.proto_edit.toPlainText() or "// proto"
                ds = ed.desc_edit.text() or "(No description)"
                sc = ed.source_edit.text()
                ps = self._get_table_data(ed.param_table)
                
                md += f"### {idx}. {n}\n\n* Prototype\n    ```c\n{indent_block(pr)}\n    ```\n* Description\n"
                for bul in ds.split("; "): md += f"    * {bul.strip()}\n"
                
                md += "* Parameters\n"
                for p in ps: md += f"    * `{p['name']}` - {p['desc']}\n"
                
                md += "* Structures and Enums\n"
                for b in ed.struct_blocks:
                    bn = b["name_edit"].text() or "Struct"
                    md += f"    * {bn}\n\n"
                    rows = [[f"`{r['name']}`", f"`{r['type']}`", r['desc']] for r in self._get_table_data(b["table"])]
                    md += align_table(["Member", "Type", "Desc."], rows) + "\n"
                
                for b in ed.enum_blocks:
                    bn = b["name_edit"].text() or "Enum"
                    enum_data = self._get_table_data(b["table"], True)
                    enum_body = f"{bn} {{\n"
                    for r in enum_data:
                        enum_body += f"    {r['name']}{' = '+v if (v:=r.get('value')) else ''},\n"
                    enum_body += "};"
                    md += f"    * {bn}\n    ```c\n{indent_block(enum_body)}\n    ```\n\n"
                
                if sc: md += f"* Source\n    * {sc}\n\n"
        self.last_md = md
        if self.preview_rendered:
            self.preview_text.setMarkdown(md)
        else:
            self.preview_text.setPlainText(md)
            
        if self.floating_preview:
            if self.preview_rendered:
                self.floating_preview.preview_text.setMarkdown(md)
            else:
                self.floating_preview.preview_text.setPlainText(md)
            self.floating_preview.apply_styles()
            
        self.status_label.setText(f"Preview updated | {len(self.api_editors)} API(s) active")

    def export_html(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export HTML", "", "HTML Files (*.html)")
        if not path: return
        mh, sl = "", ""
        for i, ed in enumerate(self.api_editors):
            n = ed.name_edit.text() or f"API {i+1}"; sl += f"<a href='#api{i}' title='{n}'>{i+1}. {n}</a>"
            ah = f"<div class='api-sec' id='api{i}'><h2>{i+1}. {n}</h2><span class='tag'>{ed.cat_combo.currentText()}</span>"
            proto = html.escape(ed.proto_edit.toPlainText())
            ah += f"<h3>Prototype</h3><div class='code-block'><pre><code class='language-c'>{proto}</code></pre></div><h3>Description</h3>"
            for bul in ed.desc_edit.text().split("; "): ah += f"<p>• {bul.strip()}</p>"
            ah += "<h3>Parameters</h3><ul>"
            for p in self._get_table_data(ed.param_table): ah += f"<li><code>{p['name']}</code>: {p['desc']}</li>"
            ah += "</ul>"
            
            if ed.struct_blocks or ed.enum_blocks:
                ah += "<h3>Structures and Enums</h3>"
                for b in ed.struct_blocks:
                    ah += f"<h4>{b['name_edit'].text()}</h4><table><thead><tr><th>Member</th><th>Type</th><th>Desc.</th></tr></thead><tbody>"
                    for r in self._get_table_data(b["table"]): ah += f"<tr><td><code>{r['name']}</code></td><td><code>{r['type']}</code></td><td>{r['desc']}</td></tr>"
                    ah += "</tbody></table>"
                for b in ed.enum_blocks:
                    enum_data = self._get_table_data(b['table'], True)
                    enum_code = f"enum {b['name_edit'].text()} {{\n" + "".join([f"    {r['name']}" + (f" = {r['value']}" if r.get('value') else "") + ",\n" for r in enum_data]) + "};"
                    enum_esc = html.escape(enum_code)
                    ah += f"<h4>{b['name_edit'].text()}</h4><div class='code-block'><pre><code class='language-c'>{enum_esc}</code></pre></div>"
            
            if ed.source_edit.text(): ah += f"<h3>Source</h3><p>{ed.source_edit.text()}</p>"
            ah += "</div>"; mh += ah
        with open(path, "w", encoding="utf-8") as f: 
            f.write(HTML_TEMPLATE.format(
                doc_title=self.doc_title_edit.text() or "API Documentation",
                sidebar_links=sl, 
                main_content=mh
            ))

    def apply_styles(self):
        bg, fg, acc, br, sc = [theme_manager.get_color(k) for k in ["bg_primary", "fg_primary", "accent", "border", "bg_secondary"]]
        self.apply_mica(dark_mode=theme_manager.current_theme_name != "ocean")
        
        ui_font = theme_manager.get_ui_font_base().family()
        mono_font = theme_manager.get_mono_font().family()
        
        # Base Styles & Global Scrollbar Override
        scroll_qss = f"QScrollBar:vertical {{ border: none; background: {sc}; width: 10px; margin: 0px; }} QScrollBar::handle:vertical {{ background: {br}; min-height: 20px; border-radius: 5px; }} QScrollBar::handle:vertical:hover {{ background: {acc}; }} QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }} QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: none; }} QScrollBar:horizontal {{ border: none; background: {sc}; height: 10px; margin: 0px; }} QScrollBar::handle:horizontal {{ background: {br}; min-width: 20px; border-radius: 5px; }} QScrollBar::handle:horizontal:hover {{ background: {acc}; }} QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0px; }} QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{ background: none; }}"
        
        self.setStyleSheet(f"""
            QWidget {{ background-color: {bg}; color: {fg}; font-family: '{ui_font}'; }}
            QToolTip {{
                background-color: {sc};                color: {acc}; 
                border: 1px solid {acc}; 
                padding: 4px 8px; 
                border-radius: 4px;
                font-weight: bold;
            }}
            {scroll_qss}
        """)
        self.title_label.setStyleSheet(f"color: {fg}; font-family: '{ui_font}'; font-weight: bold; background: transparent;")
        
        for b, n in [(self.btn_min, "min"), (self.btn_max, "max" if not self.isMaximized() else "restore"), (self.btn_close, "close")]:
            b.setIcon(icon_manager.load_icon(n, fg, 16)); b.setStyleSheet(f"QPushButton{{border:none;background:transparent;}}QPushButton:hover{{background:{'#e81123' if n=='close' else 'rgba(128,128,128,0.2)'};}}")
        
        iq = f"QLineEdit, QTextEdit, QTableWidget {{ background: {sc}; color: {fg}; border: 1px solid {br}; border-radius: 4px; padding: 5px; font-family: '{ui_font}'; }}"
        iq_mono = iq.replace(f"font-family: '{ui_font}'", f"font-family: '{mono_font}'")
        
        # Style for QLineEdit when used inside QTableWidget (cellWidget)
        it_qss = f"""
            QTableWidget QLineEdit[persistent="true"] {{ 
                background: transparent; 
                border: none; 
                padding: 0px; 
                margin: 0px; 
                color: {fg}; 
                font-family: '{mono_font}'; 
            }}
            QTableWidget QLineEdit {{ 
                background: {sc}; 
                border: 1px solid {acc}; 
                border-radius: 0px;
                color: {fg}; 
                font-family: '{ui_font}'; 
                padding: 0px 3px;
                margin: 0px;
            }}
        """
        
        iq += "QTabWidget::pane { border: 1px solid " + br + "; } "
        iq += "QTabBar::tab { background: " + bg + "; color: " + fg + "; padding: 8px 15px; border: 1px solid " + br + "; border-top-left-radius: 6px; border-top-right-radius: 6px; min-width: 80px; } "
        iq += "QTabBar::tab:last { min-width: 30px; padding: 8px 5px; } "
        iq += "QTabBar::tab:selected { background: " + sc + "; border-bottom: 2px solid " + acc + "; } "
        iq += "QTabBar::close-button { image: " + icon_manager.get_icon_css_url("close", fg, 12) + "; subcontrol-position: right; margin-right: 5px; } "
        iq += "QTabBar::close-button:hover { background: rgba(232, 17, 35, 0.8); border-radius: 2px; } "
        iq += f"QTabBar::tear {{ width: 0px; border: none; }} "
        iq += f"QTabBar QToolButton {{ background: {sc}; border: none; border-left: 1px solid {br}; width: 25px; }} "
        iq += f"QTabBar QToolButton:hover {{ background: {acc}; }} "
        iq += f"QTabBar QToolButton:disabled {{ background: {bg}; opacity: 0.5; }} "
        # Ensure scroll buttons use themed arrows if possible, or just theme the background
        iq += "QTabBar { qproperty-drawBase: 0; } "

        if self.preview_rendered:
            self.preview_text.setStyleSheet(iq)
        else:
            self.preview_text.setStyleSheet(iq_mono)

        self.api_tabs.setStyleSheet(iq)
        self.rail.setStyleSheet(f"background: {sc}; border-right: 1px solid {br};")
        self.status_bar.setStyleSheet(f"background: {sc}; border-top: 1px solid {br}; color: {fg};")
        
        nav_qss = f"QPushButton {{ border: none; border-radius: 8px; background: transparent; }} QPushButton:hover {{ background: {acc}; }}"
        for b in [self.btn_import, self.btn_export, self.btn_preview, self.btn_theme]:
            b.setStyleSheet(nav_qss)
            b.setIcon(icon_manager.load_icon(b.property("icon_name"), fg, 22))
        
        bq = f"QPushButton {{ background: {acc}; color: {theme_manager.get_color('fg_on_accent')}; border-radius: 6px; font-weight: bold; border: none; padding: 5px 15px; font-family: '{ui_font}'; }} QPushButton:hover {{ background: {fg}; color: {bg}; }}"
        for b in [self.btn_copy, self.btn_mode, self.btn_pop]: b.setStyleSheet(bq)
        
        # 6. Editor Specific Styles
        self.doc_title_edit.setStyleSheet(iq)
        self.splitter.setStyleSheet(f"QSplitter::handle {{ background: {br}; }}")
        
        hq = f"QHeaderView::section {{ background: {sc}; color: {acc}; padding: 5px; border: none; border-bottom: 1px solid {br}; font-weight: bold; font-family: '{ui_font}'; }}"
        sq = f"""
            QTableWidget {{ 
                selection-background-color: {acc}; 
                selection-color: {theme_manager.get_color('fg_on_accent')}; 
                alternate-background-color: {theme_manager.get_color('bg_primary')}; 
                background-color: {sc};
                gridline-color: transparent;
                outline: none;
            }}
            QTableWidget::item:selected {{ background-color: {acc}; color: {theme_manager.get_color('fg_on_accent')}; }}
            QTableWidget::item {{ border: none; padding: 4px 6px; }}
            QTableWidget::item:focus {{ border: none; outline: none; }}
        """

        for ed in self.api_editors:
            for w in [ed.name_edit, ed.desc_edit, ed.source_edit, ed.scroll, ed.param_table, ed.s_container, ed.e_container]: 
                w.setStyleSheet(iq + sq + it_qss)
            ed.param_table.horizontalHeader().setStyleSheet(hq)
            # Optimize column widths
            ed.param_table.setColumnWidth(0, 150)
            ed.param_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Interactive)
            ed.param_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)

            ed.proto_edit.setStyleSheet(iq_mono)
            
            # Icons for API level buttons
            ic_fg = theme_manager.get_color("fg_on_accent")
            ed.btn_add_p.setIcon(icon_manager.load_icon("plus", ic_fg, 16))
            ed.btn_rem_p.setIcon(icon_manager.load_icon("trash", ic_fg, 16))
            ed.btn_new_s.setIcon(icon_manager.load_icon("plus", ic_fg, 16))
            ed.btn_new_e.setIcon(icon_manager.load_icon("plus", ic_fg, 16))
            ed.btn_parse.setIcon(icon_manager.load_icon("filter", ic_fg, 16))
            
            for b in [ed.btn_add_p, ed.btn_rem_p, ed.btn_new_s, ed.btn_new_e, ed.btn_parse]: b.setStyleSheet(bq)
            
            for blk in ed.struct_blocks + ed.enum_blocks:
                blk["widget"].setStyleSheet(f".QFrame {{ background: {bg}; border: 1px solid {br}; border-radius: 6px; padding: 5px; }}")
                blk["name_edit"].setStyleSheet(iq)
                blk["table"].setStyleSheet(iq_mono + sq + it_qss)
                blk["table"].horizontalHeader().setStyleSheet(hq)
                
                # Optimize column widths for blocks
                if blk["table"].columnCount() == 3: # Struct
                    blk["table"].setColumnWidth(0, 120)
                    blk["table"].setColumnWidth(1, 180) # Increased from 120
                    blk["table"].horizontalHeader().setSectionResizeMode(0, QHeaderView.Interactive)
                    blk["table"].horizontalHeader().setSectionResizeMode(1, QHeaderView.Interactive)
                    blk["table"].horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
                else: # Enum
                    blk["table"].setColumnWidth(0, 150)
                    blk["table"].horizontalHeader().setSectionResizeMode(0, QHeaderView.Interactive)
                    blkSection = blk["table"].horizontalHeader()
                    blkSection.setSectionResizeMode(1, QHeaderView.Stretch)

                # Icons for block level buttons
                blk["btns"][0].setIcon(icon_manager.load_icon("plus", ic_fg, 14)) # Add Member/Item
                blk["btns"][1].setIcon(icon_manager.load_icon("trash", ic_fg, 14)) # Remove Selected
                # Close button already has icon set in add_block, but we can refresh color
                blk["btns"][2].setIcon(icon_manager.load_icon("close", "#FFFFFF", 14)) 
                for b in blk["btns"]: b.setStyleSheet(bq)


if __name__ == "__main__":
    app = QApplication(sys.argv); t = QTimer(); t.start(500); t.timeout.connect(lambda: None); w = APIDocGeneratorWindow(); w.show()
    signal.signal(signal.SIGINT, lambda s, f: w.close()); sys.exit(app.exec())
