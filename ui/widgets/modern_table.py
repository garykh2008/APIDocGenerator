from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QMenu, QAbstractItemView, QToolTip, QLineEdit, QCompleter
from PySide6.QtCore import Qt, QTimer, QEvent
from PySide6.QtGui import QAction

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
