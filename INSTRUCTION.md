# 現代化 Python 專案範本 (Project Template)

這套範本擷取自 **driver-dev-dashboard** 的核心架構，是一個專為 Windows 11 原生視覺設計的快速開發起點。

## 包含模組 (Modules Included)

| 模組 | 路徑 | 說明 |
| :--- | :--- | :--- |
| **Native Window** | `ui/utils/native_window.py` | 支援 Mica 效果、原生圓角、Aero Snap 與陰影。 |
| **Theme Engine** | `ui/styles/theme_manager.py` | 內建 11 套專業配色，支援全域字體、主題即時切換、QComboBox 下拉樣式、QToolTip 樣式與 Hover 顏色管理。 |
| **Config Base** | `core/config_manager.py` | 設定管理框架，支援 INI 與 JSON 格式的持久化儲存。 |
| **Icon Manager** | `ui/utils/icon_manager.py` | 支援 SVG 即時變色與內存快取，節省重複渲染開銷。 |
| **Notification** | `utils/notification_manager.py` | 透過 PowerShell 發送 Windows Toast 通知，無須額外依賴。 |

## 快速開始 (Quick Start)

1. **安裝依賴**: 確保您的 Python 環境已安裝 PySide6。在目錄下執行：
   ```bash
   pip install -r requirements.txt
   ```
2. **複製檔案**: 將 `project_template` 目錄下的所有內容複製到您的新專案。
2. **執行範例**: 執行 `python main.py` 即可看到具備主題切換功能的無邊框視窗。
3. **擴充開發**:
   - 在 `core/config_manager.py` 中擴充您需要的 Key。
   - 在 `main.py` 的 `DemoWindow` 中添加您的功能元件。
4. **打包釋出**:
   - 點擊執行 `build_exe.bat`。
   - 完成後可在 `dist/ModernApp` 目錄中找到可發佈的執行檔。

## 重要提醒與開發陷阱 (Important Reminders)

在使用此範本開發時，請務必注意以下事項，以避免開發過程中常見的錯誤：

### 1. QApplication 初始化順序
**關鍵**：必須在程式進入點（`main`）中先建立 `QApplication(sys.argv)` 實例，才能存取任何繼承自 `QObject` 的單例（如 `ThemeManager` 或 `IconManager`）。若順序顛倒，會導致 C++ 底層對象未建立而引發 `RuntimeError`。

### 2. 訊號連接順序 (Connect before Set)
**關鍵**：在初始化視窗時，建議**先連接** `theme_changed` 訊號到您的 UI 更新方法，**之後再呼叫** `set_theme`。這樣初始主題的套用也會被正確偵測並觸發 UI 渲染。

### 3. QSS 樣式表語法
**關鍵**：在樣式表 (QSS) 中使用 `url()` 語法時，括號內**絕對不能留空**。如果 `url()` 內沒有路徑，Qt 引擎會持續嘗試開啟空檔案，導致終端機噴出大量的 `QFSFileEngine::open: No file name specified` 警告。

### 4. 資源路徑管理 (Assets)
**關鍵**：`IconManager` 預設使用相對於模組的相對路徑。若您改變了 `assets/` 資料夾的相對位置，請務必在 `IconManager` 初始化或執行時透過 `set_assets_dir()` 更新路徑，否則圖標將無法顯示。

### 5. 視窗按鈕失效 (Broken Window Buttons)
**關鍵**：`NativeWindowMixin` 透過 `nativeEvent` 攔截 Windows 訊息。若標題列按鈕點擊無效，通常是以下原因：
- **Class Name 不符**：`native_window.py` 預設只放行 `QPushButton`、`QComboBox` 與 `QLineEdit` 的點擊事件。若改用 `QToolButton` 或自定義元件，必須在 `WM_NCHITTEST` 邏輯中加入該類別名稱。
- **Z-order 遮擋**：標題列上方若有其他透明 Widget 遮擋，會導致 `childAt(pt)` 抓不到按鈕，進而使按鈕區域變為「可拖拽標題欄」而無法點擊。
- **高度不匹配**：`setup_native_window` 設定的 `title_bar_height` 必須與您 UI 中實際標題列的高度一致。

### 6. 調色盤遺失與粉紅色警告
**關鍵**：`ThemeManager.get_color()` 若要求的 Key 不存在，會預設回傳 **#FF00FF (刺眼粉紅色)**。若看到此顏色，請檢查您的 `apply_styles` 是否引用了調色盤中未定義的顏色（例如誤用 `bg_secondary` 代替 `bg_primary`）。

### 7. 動態圖標變色 (Dynamic Icon Recoloring)
**關鍵**：Qt 的 QSS 樣式表無法直接改變 SVG 圖標的顏色（透過 `setIcon` 設定的圖標）。若需要在按鈕 Hover 時同步改變圖標顏色以保持對比度（例如背景反轉時），建議做法如下：
- **Event Filter**：為按鈕安裝 `installEventFilter(self)`，並在 `eventFilter` 中監聽 `QEvent.Enter` 與 `QEvent.Leave` 事件。
- **即時重繪**：在事件觸發時，呼叫 `icon_manager.load_icon(name, color, size)` 重新載入對應顏色的圖標並重新 `setIcon`。
- **配合主題**：引用調色盤中的 `fg_on_accent` 或 `accent` 等 Key，確保圖標變色邏輯在所有主題下都能維持視覺一致性。

### 8. Mica 背景渲染與殘影問題 (Mica Ghosting Issues)
**關鍵**：在啟用 Mica 效果時，若處理不當會導致嚴重的殘影（視窗重疊或移動時背景不更新）：
- **禁止全域透明**：絕對不要將 `QMainWindow` 或 `centralWidget` 的背景設為 `transparent`。雖然這能顯出 Mica 效果，但會導致 Qt 的繪圖緩衝區無法正確清除。
- **正確做法**：將主視窗背景設為主題的實體顏色（如 `bg_primary`）。Windows 11 的 DWM 引擎會自動將 Mica 質感與此實體背景進行混合，既能保有質感又能確保渲染正確。
- **捲軸背景**：避免捲軸背景設為 `transparent`，應使用與父元件一致的實體顏色。

### 9. 標題列按鈕對齊與樣式 (Title Bar Button Alignment)
**關鍵**：自定義標題列按鈕（如主題切換、最小化/最大化）常出現圖示偏移或 Hover 背景不對稱：
- **精確尺寸**：必須明確設定 `setFixedSize(45, 45)` 與 `setIconSize(QSize(16, 16))` (或自定義尺寸)。
- **強制置中**：在 QSS 中為這些按鈕設定 `padding: 0;` 與 `border: none;`，否則內建的邊距會導致圖示偏離幾何中心。
- **隔離 objectName**：為不同類別的按鈕設定 `setObjectName`，以便在 `apply_styles` 中進行精確的樣式隔離。

### 10. 視窗狀態切換圖示同步 (Window State Icon Sync)
**關鍵**：當視窗從「普通」切換至「最大化」時，中間的按鈕圖示必須同步從 `max` 變更為 `restore`：
- **主動觸發**：在 `_toggle_maximize` 或 `changeEvent` 邏輯中，必須手動呼叫一次 `apply_styles()` 或圖示更新函式。否則圖示會停留在舊狀態，甚至發生圖示重疊繪製的現象。

---
*Created by Gemini CLI Assistant - 2026*
