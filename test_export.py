import sys
import os
from PySide6.QtWidgets import QApplication
from ui.windows.main_window import APIDocGeneratorWindow

app = QApplication(sys.argv)
win = APIDocGeneratorWindow()

# Setup test data
ed1 = win.api_editors[0]
ed1.name_edit.setText("API_1")
ed1.cat_combo.setCurrentText("PHL API")
ed1.source_edit.setText("src/core.c")

ed2 = win.add_api_tab()
ed2.name_edit.setText("API_2")
ed2.cat_combo.setCurrentText("Exported API")
ed2.source_edit.setText("src/utils.c")

# Mock QFileDialog.getSaveFileName
from PySide6.QtWidgets import QFileDialog
def mock_get_save_file_name(*args, **kwargs):
    return ("/tmp/test_export.html", "")

QFileDialog.getSaveFileName = mock_get_save_file_name

# Trigger export
win.export_html()

# Verify output
with open("/tmp/test_export.html", "r") as f:
    content = f.read()

assert 'id="categoryFilter"' in content
assert 'id="sourceFilter"' in content
assert "data-category='PHL API'" in content
assert "data-source='src/core.c'" in content
assert "data-category='Exported API'" in content
assert "data-source='src/utils.c'" in content

print("Tests passed successfully!")
