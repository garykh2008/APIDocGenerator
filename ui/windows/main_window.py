import json
import re
import html
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QFileDialog, QTabWidget, QFrame,
    QTabBar, QSplitter, QTextEdit, QHeaderView
)
from PySide6.QtCore import Qt, QStringListModel
from ui.utils.native_window import NativeWindowMixin
from ui.utils.icon_manager import icon_manager
from ui.styles.theme_manager import theme_manager
from core.config_manager import config_manager
from core.templates import HTML_TEMPLATE
from ui.widgets.api_editor import APIEditorWidget
from ui.windows.preview_window import PreviewWindow, VERSION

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
        self.btn_export = self._create_nav_btn("export", "Export HTML & MD", self.export_html)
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
        path, _ = QFileDialog.getSaveFileName(self, "Export Documentation", "", "HTML Files (*.html)")
        if not path: return

        # Make sure the preview represents the current state
        self.update_preview()

        mh, sl = "", ""
        for i, ed in enumerate(self.api_editors):
            n = ed.name_edit.text() or f"API {i+1}"
            cat_val = html.escape(ed.cat_combo.currentText() or "")
            src_val = html.escape(ed.source_edit.text() or "")
            sl += f"<a href='#api{i}' title='{n}' data-category='{cat_val}' data-source='{src_val}'>{i+1}. {n}</a>"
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

        md_path = path
        if md_path.lower().endswith('.html'):
            md_path = md_path[:-5] + '.md'
        else:
            md_path += '.md'

        md_content = self.last_md
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md_content)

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
