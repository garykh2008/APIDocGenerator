import React, { useState, useEffect, useRef } from 'react';
import MarkdownIt from 'markdown-it';
import { 
  Plus, Trash2, FolderPlus, Download, Copy, Sun, Eye, EyeOff, ExternalLink, 
  Settings, ChevronRight, HelpCircle, Save, FileCode, CheckCircle, Code, ListPlus
} from 'lucide-react';

const mdParser = new MarkdownIt({ html: true, linkify: true, breaks: true });

const THEMES = {
  nord: {
    name: "Nord Classic",
    bg: "bg-[#2e3440]",
    text: "text-[#eceff4]",
    sidebar: "bg-[#242933]",
    card: "bg-[#3b4252]",
    cardHeader: "bg-[#434c5e]",
    accent: "bg-[#88c0d0] text-[#2e3440] hover:bg-[#8fbcbb]",
    secondary: "bg-[#4c566a] text-[#eceff4] hover:bg-[#434c5e]",
    border: "border-[#4c566a]",
    input: "bg-[#2e3440] border-[#4c566a] text-[#eceff4] focus:border-[#88c0d0]",
    tabActive: "bg-[#3b4252] border-t-2 border-t-[#88c0d0] text-[#eceff4]",
    tabInactive: "bg-[#2e3440] text-[#d8dee9] hover:bg-[#3b4252]"
  },
  dracula: {
    name: "Dracula",
    bg: "bg-[#282a36]",
    text: "text-[#f8f8f2]",
    sidebar: "bg-[#1d1f27]",
    card: "bg-[#21222c]",
    cardHeader: "bg-[#282a36]",
    accent: "bg-[#bd93f9] text-[#282a36] hover:bg-[#ff79c6]",
    secondary: "bg-[#44475a] text-[#f8f8f2] hover:bg-[#6272a4]",
    border: "border-[#44475a]",
    input: "bg-[#282a36] border-[#44475a] text-[#f8f8f2] focus:border-[#bd93f9]",
    tabActive: "bg-[#21222c] border-t-2 border-t-[#bd93f9] text-[#f8f8f2]",
    tabInactive: "bg-[#1d1f27] text-[#6272a4] hover:bg-[#21222c]"
  },
  cyber: {
    name: "Cyberpunk",
    bg: "bg-[#0b0f19]",
    text: "text-[#00ffcc]",
    sidebar: "bg-[#030712]",
    card: "bg-[#111827] border border-[#f43f5e]",
    cardHeader: "bg-[#1f2937] border-b border-[#f43f5e]",
    accent: "bg-[#f43f5e] text-white hover:bg-[#ff2e93]",
    secondary: "bg-[#374151] text-[#00ffcc] hover:bg-[#4b5563]",
    border: "border-[#f43f5e]",
    input: "bg-[#030712] border-[#00ffcc] text-[#00ffcc] focus:border-[#f43f5e]",
    tabActive: "bg-[#111827] border-t-2 border-t-[#f43f5e] text-[#00ffcc]",
    tabInactive: "bg-[#030712] text-[#9ca3af] hover:bg-[#111827]"
  },
  ocean: {
    name: "Ocean Deep",
    bg: "bg-[#0f1e2d]",
    text: "text-[#e2e8f0]",
    sidebar: "bg-[#08121d]",
    card: "bg-[#172a3a]",
    cardHeader: "bg-[#22384a]",
    accent: "bg-[#38bdf8] text-[#0f1e2d] hover:bg-[#0ea5e9]",
    secondary: "bg-[#334155] text-[#e2e8f0] hover:bg-[#1e293b]",
    border: "border-[#334155]",
    input: "bg-[#0f1e2d] border-[#334155] text-[#e2e8f0] focus:border-[#38bdf8]",
    tabActive: "bg-[#172a3a] border-t-2 border-t-[#38bdf8] text-[#e2e8f0]",
    tabInactive: "bg-[#08121d] text-[#94a3b8] hover:bg-[#172a3a]"
  }
};

// 同源部署：生產環境由 FastAPI 直接提供靜態檔；開發環境由 Vite proxy 轉發 /api 至 :8000
const API_BASE = "";

function getToken() {
  return localStorage.getItem("apidoc_token") || "";
}

// 統一的 API 呼叫層：自動附帶授權 token，遇 401 廣播事件讓 App 退回登入畫面
async function apiFetch(url, options = {}) {
  const headers = { ...(options.headers || {}) };
  const tok = getToken();
  if (tok) headers["Authorization"] = "Bearer " + tok;
  const res = await fetch(API_BASE + url, { ...options, headers });
  if (res.status === 401) {
    localStorage.removeItem("apidoc_token");
    window.dispatchEvent(new Event("apidoc-unauthorized"));
  }
  return res;
}

function LoginScreen({ onSuccess }) {
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const res = await fetch(API_BASE + "/api/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ password }),
      });
      if (!res.ok) {
        setError("密碼錯誤，請重試。");
        setBusy(false);
        return;
      }
      const data = await res.json();
      localStorage.setItem("apidoc_token", data.token);
      onSuccess();
    } catch (err) {
      setError("無法連線到伺服器：" + err.message);
      setBusy(false);
    }
  };

  return (
    <div className="flex h-screen w-screen items-center justify-center bg-[#2e3440] text-[#eceff4]">
      <form onSubmit={submit} className="w-[360px] rounded-2xl border border-[#4c566a] bg-[#3b4252] p-8 shadow-2xl space-y-5">
        <div className="flex items-center gap-3">
          <div className="w-11 h-11 rounded-xl bg-gradient-to-br from-cyan-400 to-blue-600 flex items-center justify-center">
            <FileCode className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="text-base font-bold">APIDocGenerator</h1>
            <p className="text-xs opacity-60">請輸入存取密碼</p>
          </div>
        </div>
        <input
          type="password"
          autoFocus
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Password"
          className="w-full px-3 py-2 rounded-lg text-sm border outline-none bg-[#2e3440] border-[#4c566a] text-[#eceff4] focus:border-[#88c0d0]"
        />
        {error && <p className="text-xs text-red-400">{error}</p>}
        <button
          type="submit"
          disabled={busy}
          className="w-full px-4 py-2 rounded-lg text-sm font-semibold bg-[#88c0d0] text-[#2e3440] hover:bg-[#8fbcbb] disabled:opacity-50"
        >
          {busy ? "登入中…" : "登入"}
        </button>
      </form>
    </div>
  );
}

function PreviewOnlyPage() {
  const [data, setData] = useState({ markdown: "", html: "" });
  const [mode, setMode] = useState("html"); // 預設為 html
  
  useEffect(() => {
    // 建立 BroadcastChannel 接收資料
    const channel = new BroadcastChannel("apidoc_preview_channel");
    channel.onmessage = (event) => {
      if (event.data && typeof event.data === "object") {
        setData({
          markdown: event.data.markdown || "",
          html: event.data.html || ""
        });
      }
    };
    
    return () => {
      channel.close();
    };
  }, []);

  return (
    <div className="w-screen h-screen flex flex-col overflow-hidden bg-[#1e222b]">
      {/* 頂部切換 Tab */}
      <div className="flex items-center justify-between px-6 py-3 bg-[#242933] border-b border-[#4c566a] shrink-0">
        <div className="flex items-center gap-2">
          <span className="text-xs font-bold uppercase tracking-wider text-[#88c0d0]">Preview Window</span>
        </div>
        <div className="flex bg-[#2e3440] p-1 rounded-lg border border-[#4c566a]">
          <button 
            onClick={() => setMode("source")}
            className={`px-3 py-1 text-xs font-semibold rounded-md transition-all cursor-pointer ${
              mode === "source" ? "bg-[#88c0d0] text-[#2e3440]" : "text-[#d8dee9] hover:text-white"
            }`}
          >
            Source
          </button>
          <button 
            onClick={() => setMode("markdown")}
            className={`px-3 py-1 text-xs font-semibold rounded-md transition-all cursor-pointer ${
              mode === "markdown" ? "bg-[#88c0d0] text-[#2e3440]" : "text-[#d8dee9] hover:text-white"
            }`}
          >
            Markdown Render
          </button>
          <button 
            onClick={() => setMode("html")}
            className={`px-3 py-1 text-xs font-semibold rounded-md transition-all cursor-pointer ${
              mode === "html" ? "bg-[#88c0d0] text-[#2e3440]" : "text-[#d8dee9] hover:text-white"
            }`}
          >
            Exported HTML
          </button>
        </div>
      </div>

      {/* 預覽主內容區 */}
      <div className="flex-1 overflow-hidden">
        {mode === "source" && (
          <div className="w-full h-full p-6 overflow-y-auto font-mono text-[11px] leading-relaxed text-[#d8dee9] bg-[#2e3440] select-text">
            <pre className="whitespace-pre-wrap">{data.markdown || "*Markdown source is empty*"}</pre>
          </div>
        )}
        
        {mode === "markdown" && (
          <div className="w-full h-full p-8 overflow-y-auto bg-[#0d1117] select-text">
            <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/github-markdown-css/5.2.0/github-markdown.min.css" />
            <div 
              className="markdown-body bg-transparent text-xs break-words"
              dangerouslySetInnerHTML={{ __html: mdParser.render(data.markdown || "*No content to preview*") }}
            />
          </div>
        )}

        {mode === "html" && (
          <div className="w-full h-full bg-white">
            <iframe 
              srcDoc={data.html} 
              className="w-full h-full border-none"
              title="API Documentation Preview"
            />
          </div>
        )}
      </div>
    </div>
  );
}

function TypeAutocompleteInput({ value, onChange, knownTypes, themeClass, placeholder, theme }) {
  const [isOpen, setIsOpen] = useState(false);
  const [filterText, setFilterText] = useState(value || "");
  const containerRef = useRef(null);

  // 監聽外部 value 變更
  useEffect(() => {
    setFilterText(value || "");
  }, [value]);

  // 點選外部關閉選單
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (containerRef.current && !containerRef.current.contains(event.target)) {
        setIsOpen(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const defaultTypes = ["int", "char", "void", "uint8_t", "uint16_t", "uint32_t", "float", "double", "char*"];
  const allOptions = Array.from(new Set([...knownTypes, ...defaultTypes])).sort();
  
  const filteredOptions = allOptions.filter(opt => 
    opt.toLowerCase().includes((filterText || "").toLowerCase())
  );

  const handleSelect = (opt) => {
    onChange(opt);
    setFilterText(opt);
    setIsOpen(false);
  };

  return (
    <div ref={containerRef} className="relative w-full">
      <input 
        type="text"
        value={filterText}
        onChange={(e) => {
          setFilterText(e.target.value);
          onChange(e.target.value);
        }}
        onFocus={() => setIsOpen(true)}
        placeholder={placeholder}
        className={`w-full px-2 py-0.5 rounded border outline-none font-mono text-xs ${themeClass}`}
      />
      {isOpen && filteredOptions.length > 0 && (
        <div className={`absolute left-0 right-0 mt-1 max-h-40 overflow-y-auto rounded-lg border shadow-2xl z-50 py-1 select-none text-left ${theme?.border || "border-slate-700"} ${theme?.sidebar || "bg-[#2e3440]"}`}>
          {filteredOptions.map((opt, i) => (
            <div
              key={i}
              onMouseDown={() => handleSelect(opt)}
              className="px-2 py-1 text-[11px] hover:bg-white/10 cursor-pointer transition-all font-mono"
            >
              {opt}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function App() {
  const queryParams = new URLSearchParams(window.location.search);
  const isPreviewMode = queryParams.get("mode") === "preview";

  if (isPreviewMode) {
    return <PreviewOnlyPage />;
  }

  const [docTitle, setDocTitle] = useState("API Definition");
  const [apis, setApis] = useState([]);
  const [activeTab, setActiveTab] = useState(0);
  
  const [markdown, setMarkdown] = useState("");
  const [previewHtml, setPreviewHtml] = useState(""); // 儲存包含側邊欄的完整 HTML 格式以供分離視窗使用
  const [currentTheme, setCurrentTheme] = useState("nord");
  const [statusMessage, setStatusMessage] = useState("Ready");
  const [statusType, setStatusType] = useState("info"); // "info" | "error"
  const [knownTypes, setKnownTypes] = useState([]);
  const [newTypeName, setNewTypeName] = useState("");
  const [showHelpModal, setShowHelpModal] = useState(false);

  // 未儲存變更指示
  const [isDirty, setIsDirty] = useState(false);

  // Paste C Code 對話框
  const [pasteModal, setPasteModal] = useState({ open: false, kind: null, index: null });
  const [pasteCode, setPasteCode] = useState("");

  // 授權狀態：authRequired 為 null 代表尚未確認
  const [authRequired, setAuthRequired] = useState(null);
  const [authed, setAuthed] = useState(false);

  // 專案管理
  const [projects, setProjects] = useState([]);
  const [showProjectModal, setShowProjectModal] = useState(false);

  const dragItem = useRef();
  const dragOverItem = useRef();
  const floatingWindowRef = useRef(null);
  const broadcastChannelRef = useRef(null);
  const protoRef = useRef(null);
  const fileInputRef = useRef(null);
  const statusTimerRef = useRef(null);
  const savedSnapshotRef = useRef(null); // 上次「儲存/開啟/匯入」時的內容快照，用於判斷 isDirty
  const didInitRef = useRef(false);

  const t = THEMES[currentTheme];

  useEffect(() => {
    broadcastChannelRef.current = new BroadcastChannel("apidoc_preview_channel");
    return () => {
      if (broadcastChannelRef.current) broadcastChannelRef.current.close();
    };
  }, []);

  // 授權檢查：確認是否需要密碼，若已持有 token 則視為已登入（無效會在首個 401 被踢回）
  useEffect(() => {
    fetch(API_BASE + "/api/auth/status")
      .then(r => r.json())
      .then(data => {
        setAuthRequired(data.required);
        setAuthed(!data.required || !!getToken());
      })
      .catch(() => {
        setAuthRequired(false);
        setAuthed(true);
      });

    const onUnauthorized = () => setAuthed(false);
    window.addEventListener("apidoc-unauthorized", onUnauthorized);
    return () => window.removeEventListener("apidoc-unauthorized", onUnauthorized);
  }, []);

  // 監聽 apis 與 activeTab 變更以自動調整 Prototype Textarea 的高度
  useEffect(() => {
    const adjustHeight = () => {
      if (protoRef.current) {
        protoRef.current.style.height = "auto";
        protoRef.current.style.height = protoRef.current.scrollHeight + "px";
      }
    };
    
    adjustHeight(); // 立即調整

    // 延遲再次調整，避免在 React 狀態批次更新或匯入 Markdown 時 DOM 尚未完成渲染
    const timer = setTimeout(adjustHeight, 50);
    return () => clearTimeout(timer);
  }, [apis, activeTab]);

  // 1. 登入後載入後端 config、已知類型，並還原自動儲存的草稿（僅執行一次）
  useEffect(() => {
    if (!authed || didInitRef.current) return;
    didInitRef.current = true;

    apiFetch(`/api/config`)
      .then(r => r.json())
      .then(data => {
        if (data.theme && THEMES[data.theme]) {
          setCurrentTheme(data.theme);
        }
        if (data.known_types) {
          setKnownTypes(data.known_types);
        }
      })
      .catch(err => showStatus("Error connecting to backend: " + err.message));

    // 還原上次未儲存的草稿；若無則建立空白 API 分頁
    let initTitle = "API Definition";
    let initApis = [createEmptyApi("API_1")];
    try {
      const draft = JSON.parse(localStorage.getItem("apidoc_draft") || "null");
      if (draft && Array.isArray(draft.apis) && draft.apis.length) {
        initTitle = draft.docTitle || initTitle;
        initApis = draft.apis;
        showStatus("Restored unsaved draft");
      }
    } catch { /* 忽略損壞的草稿 */ }

    setDocTitle(initTitle);
    setApis(initApis);
    // 以初始內容作為基準快照，避免剛開啟就被標記為未儲存
    savedSnapshotRef.current = JSON.stringify({ docTitle: initTitle, apis: initApis });
  }, [authed]);

  // 1b. 追蹤未儲存變更並自動儲存草稿到 localStorage
  useEffect(() => {
    if (!authed || apis.length === 0) return;
    const snapshot = JSON.stringify({ docTitle, apis });
    setIsDirty(snapshot !== savedSnapshotRef.current);
    const id = setTimeout(() => {
      try { localStorage.setItem("apidoc_draft", snapshot); } catch { /* 容量已滿等，略過 */ }
    }, 800);
    return () => clearTimeout(id);
  }, [apis, docTitle, authed]);

  // 2. 當 apis 或 docTitle 變動時，呼叫後端更新 Markdown 預覽
  useEffect(() => {
    if (apis.length === 0) return;
    
    // 即時發送請求生成 Markdown 與 HTML
    apiFetch(`${API_BASE}/api/preview`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ doc_title: docTitle, apis })
    })
      .then(r => r.json())
      .then(data => {
        setMarkdown(data.markdown);
        setPreviewHtml(data.html_full);
        
        // 同步廣播給分離的預覽視窗 (傳遞包含側邊欄的完整 HTML 格式)
        if (broadcastChannelRef.current) {
          broadcastChannelRef.current.postMessage({ markdown: data.markdown, html: data.html_full });
        }
      })
      .catch(err => console.error("Preview error:", err));
  }, [apis, docTitle]);

  const showStatus = (msg, type) => {
    // 未指定類型時，依訊息內容自動判斷是否為錯誤
    const kind = type || (/fail|error|cannot|invalid|blocked|empty/i.test(msg) ? "error" : "info");
    setStatusMessage(msg);
    setStatusType(kind);
    if (statusTimerRef.current) clearTimeout(statusTimerRef.current);
    // 錯誤訊息保留不自動消失，資訊訊息 5 秒後回復 Ready
    if (kind !== "error") {
      statusTimerRef.current = setTimeout(() => {
        setStatusMessage("Ready");
        setStatusType("info");
      }, 5000);
    }
  };

  // 標記目前內容為「已儲存」狀態（儲存/開啟/匯入後呼叫）
  const markSaved = (title, apisData) => {
    savedSnapshotRef.current = JSON.stringify({ docTitle: title, apis: apisData });
    setIsDirty(false);
  };

  const createEmptyApi = (name) => ({
    name: name,
    category: "General",
    prototype: "",
    description: "",
    parameters: [],
    source: "",
    structs: [],
    enums: []
  });

  // --- API Tabs 操作 ---

  const addApi = () => {
    const newName = `API_${apis.length + 1}`;
    setApis([...apis, createEmptyApi(newName)]);
    setActiveTab(apis.length);
    showStatus("Added new API entry");
  };

  const removeApi = (index, e) => {
    e.stopPropagation();
    if (apis.length <= 1) {
      showStatus("Cannot remove the last API entry!", "error");
      return;
    }
    const apiName = apis[index]?.name || `API ${index + 1}`;
    if (!window.confirm(`Remove API "${apiName}"? This cannot be undone.`)) return;
    const newApis = apis.filter((_, i) => i !== index);
    setApis(newApis);
    setActiveTab(prev => (prev >= newApis.length ? newApis.length - 1 : prev));
    showStatus("Removed API entry");
  };

  // HTML5 Drag & Drop 拖拽 Tab 排序
  const dragStart = (e, position) => {
    dragItem.current = position;
  };

  const dragEnter = (e, position) => {
    dragOverItem.current = position;
  };

  const drop = (e) => {
    const copyListItems = [...apis];
    const dragItemContent = copyListItems[dragItem.current];
    copyListItems.splice(dragItem.current, 1);
    copyListItems.splice(dragOverItem.current, 0, dragItemContent);
    dragItem.current = null;
    dragOverItem.current = null;
    setApis(copyListItems);
    
    // 同步更新當前 activeTab 的位置
    const oldActive = activeTab;
    if (oldActive === dragItem.current) {
      setActiveTab(dragOverItem.current);
    } else {
      const newIndex = copyListItems.findIndex(item => item === apis[oldActive]);
      if (newIndex !== -1) setActiveTab(newIndex);
    }
  };

  // --- API 欄位修改 ---

  const updateApiField = (field, value) => {
    const updated = [...apis];
    updated[activeTab][field] = value;
    setApis(updated);
  };

  // --- 參數表格與子區塊操作 ---

  const addParamRow = () => {
    const updated = [...apis];
    updated[activeTab].parameters.push({ name: "", desc: "" });
    setApis(updated);
  };

  const updateParamRow = (pIndex, field, value) => {
    const updated = [...apis];
    updated[activeTab].parameters[pIndex][field] = value;
    setApis(updated);
  };

  const removeParamRow = (pIndex) => {
    const updated = [...apis];
    updated[activeTab].parameters = updated[activeTab].parameters.filter((_, i) => i !== pIndex);
    setApis(updated);
  };

  // --- Struct Blocks ---

  const addStructBlock = () => {
    const updated = [...apis];
    updated[activeTab].structs.push({ name: "struct_name", members: [] });
    setApis(updated);
  };

  const updateStructName = (sIndex, value) => {
    const updated = [...apis];
    updated[activeTab].structs[sIndex].name = value;
    setApis(updated);
  };

  const addStructMemberRow = (sIndex) => {
    const updated = [...apis];
    updated[activeTab].structs[sIndex].members.push({ name: "", type: "", desc: "" });
    setApis(updated);
  };

  const updateStructMember = (sIndex, mIndex, field, value) => {
    const updated = [...apis];
    updated[activeTab].structs[sIndex].members[mIndex][field] = value;
    setApis(updated);
  };

  const removeStructMember = (sIndex, mIndex) => {
    const updated = [...apis];
    updated[activeTab].structs[sIndex].members = updated[activeTab].structs[sIndex].members.filter((_, i) => i !== mIndex);
    setApis(updated);
  };

  const removeStructBlock = (sIndex) => {
    const updated = [...apis];
    updated[activeTab].structs = updated[activeTab].structs.filter((_, i) => i !== sIndex);
    setApis(updated);
  };

  // --- Enum Blocks ---

  const addEnumBlock = () => {
    const updated = [...apis];
    updated[activeTab].enums.push({ name: "enum_name", members: [] });
    setApis(updated);
  };

  const updateEnumName = (eIndex, value) => {
    const updated = [...apis];
    updated[activeTab].enums[eIndex].name = value;
    setApis(updated);
  };

  const addEnumMemberRow = (eIndex) => {
    const updated = [...apis];
    updated[activeTab].enums[eIndex].members.push({ name: "", value: "" });
    setApis(updated);
  };

  const updateEnumMember = (eIndex, mIndex, field, value) => {
    const updated = [...apis];
    updated[activeTab].enums[eIndex].members[mIndex][field] = value;
    setApis(updated);
  };

  const removeEnumMember = (eIndex, mIndex) => {
    const updated = [...apis];
    updated[activeTab].enums[eIndex].members = updated[activeTab].enums[eIndex].members.filter((_, i) => i !== mIndex);
    setApis(updated);
  };

  const removeEnumBlock = (eIndex) => {
    const updated = [...apis];
    updated[activeTab].enums = updated[activeTab].enums.filter((_, i) => i !== eIndex);
    setApis(updated);
  };

  // --- 後端 API 解析器整合 ---

  const handleParsePrototype = () => {
    const code = apis[activeTab].prototype;
    if (!code.strip && !code.trim()) {
      showStatus("Prototype field is empty!");
      return;
    }
    apiFetch(`${API_BASE}/api/parser/prototype`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code })
    })
      .then(r => r.json())
      .then(data => {
        if (data.params) {
          const updated = [...apis];
          // 合併解析到的參數
          const currentParams = [...updated[activeTab].parameters];
          data.params.forEach(p => {
            if (!currentParams.some(x => x.name === p.name)) {
              currentParams.push(p);
            }
          });
          updated[activeTab].parameters = currentParams;
          setApis(updated);
          showStatus("Parsed prototype parameters successfully!");
        }
      })
      .catch(err => showStatus("Failed to parse prototype: " + err.message));
  };

  const openPasteModal = (kind, index) => {
    setPasteCode("");
    setPasteModal({ open: true, kind, index });
  };

  const closePasteModal = () => setPasteModal({ open: false, kind: null, index: null });

  const submitPaste = () => {
    const code = pasteCode.trim();
    if (!code) {
      showStatus("Paste field is empty!", "error");
      return;
    }
    const { kind, index } = pasteModal;
    const url = kind === "struct" ? `/api/parser/struct` : `/api/parser/enum`;
    apiFetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code })
    })
      .then(r => r.json())
      .then(data => {
        const updated = [...apis];
        const target = kind === "struct"
          ? updated[activeTab].structs[index]
          : updated[activeTab].enums[index];
        if (data.name) target.name = data.name;
        if (data.members) target.members = data.members;
        setApis(updated);
        showStatus(`Successfully parsed C ${kind === "struct" ? "Struct" : "Enum"}!`);
        closePasteModal();
      })
      .catch(err => showStatus("Failed to parse C code: " + err.message, "error"));
  };

  // --- 匯出與匯入功能 ---

  // 匯入：由瀏覽器選檔，讀取內容後送後端解析
  const handleImportFile = () => {
    if (fileInputRef.current) fileInputRef.current.click();
  };

  const onImportFileChange = (e) => {
    const file = e.target.files && e.target.files[0];
    e.target.value = ""; // 允許重複匯入同一檔案
    if (!file) return;

    const reader = new FileReader();
    reader.onload = () => {
      apiFetch(`/api/import`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ content: reader.result })
      })
        .then(r => r.json())
        .then(data => {
          const newTitle = data.doc_title || docTitle;
          const newApis = data.apis && data.apis.length ? data.apis : [createEmptyApi("API_1")];
          setDocTitle(newTitle);
          setApis(newApis);
          setActiveTab(0);
          markSaved(newTitle, newApis);
          showStatus("Imported markdown successfully from: " + file.name);
        })
        .catch(err => showStatus("Import failed: " + err.message));
    };
    reader.readAsText(file);
  };

  // 匯出：後端打包成 zip (html + md)，由瀏覽器下載
  const handleExportFile = () => {
    apiFetch(`/api/export`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ doc_title: docTitle, apis })
    })
      .then(async (res) => {
        if (!res.ok) throw new Error("Server returned " + res.status);
        const blob = await res.blob();
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        const base = (docTitle || "api_documentation").replace(/[^\w\-]+/g, "_").replace(/^_+|_+$/g, "") || "api_documentation";
        a.href = url;
        a.download = base + ".zip";
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);
        showStatus("Exported " + base + ".zip (HTML + Markdown)");
      })
      .catch(err => showStatus("Export failed: " + err.message));
  };

  // --- 專案儲存 (伺服器端) ---

  const refreshProjects = () => {
    apiFetch(`/api/projects`)
      .then(r => r.json())
      .then(data => setProjects(Array.isArray(data) ? data : []))
      .catch(err => showStatus("Failed to load projects: " + err.message));
  };

  const handleSaveProject = () => {
    const name = (docTitle || "").trim();
    if (!name) {
      showStatus("Please set a Document title before saving.", "error");
      return;
    }
    apiFetch(`/api/projects`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, doc_title: docTitle, apis })
    })
      .then(r => r.json())
      .then(() => {
        markSaved(docTitle, apis);
        showStatus(`Saved project "${name}" to server`);
      })
      .catch(err => showStatus("Save failed: " + err.message));
  };

  const handleOpenProjectModal = () => {
    refreshProjects();
    setShowProjectModal(true);
  };

  const handleLoadProject = (pid) => {
    apiFetch(`/api/projects/${pid}`)
      .then(r => r.json())
      .then(data => {
        const newTitle = data.doc_title || "API Definition";
        const newApis = data.apis && data.apis.length ? data.apis : [createEmptyApi("API_1")];
        setDocTitle(newTitle);
        setApis(newApis);
        setActiveTab(0);
        setShowProjectModal(false);
        markSaved(newTitle, newApis);
        showStatus(`Opened project "${data.name}"`);
      })
      .catch(err => showStatus("Load failed: " + err.message));
  };

  const handleDeleteProject = (pid, name, e) => {
    e.stopPropagation();
    if (!window.confirm(`Delete project "${name}" from the server? This cannot be undone.`)) return;
    apiFetch(`/api/projects/${pid}`, { method: 'DELETE' })
      .then(() => {
        refreshProjects();
        showStatus(`Deleted project "${name}"`);
      })
      .catch(err => showStatus("Delete failed: " + err.message, "error"));
  };

  const handleCopyMarkdown = () => {
    navigator.clipboard.writeText(markdown).then(() => {
      showStatus("Markdown copied to clipboard!");
    }).catch(err => {
      showStatus("Clipboard copy failed");
    });
  };

  // --- 主題與預覽切換 ---

  const toggleTheme = () => {
    const keys = Object.keys(THEMES);
    const nextIdx = (keys.indexOf(currentTheme) + 1) % keys.length;
    const nextTheme = keys[nextIdx];
    setCurrentTheme(nextTheme);
    
    // 同步到設定
    apiFetch(`${API_BASE}/api/config/theme`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ theme: nextTheme })
    }).catch(e => console.error(e));
    
    showStatus(`Theme switched to: ${THEMES[nextTheme].name}`);
  };

  // --- 浮動視窗 (Floating Preview Window) ---

  const detachPreview = () => {
    // 以瀏覽器新分頁開啟預覽頁；資料透過 BroadcastChannel 同步
    const url = `${window.location.pathname}?mode=preview`;
    const win = window.open(url, "apidoc_preview", "width=900,height=700");
    if (!win) {
      showStatus("Popup blocked — please allow popups for this site.");
      return;
    }
    // 新分頁載入完成需要一點時間才能接收廣播，延遲再送一次當前資料
    setTimeout(() => {
      if (broadcastChannelRef.current) {
        broadcastChannelRef.current.postMessage({ markdown, html: previewHtml });
      }
    }, 800);
    showStatus("Opened preview window");
  };

  // --- 已知型態管理 ---

  const handleAddKnownType = () => {
    if (newTypeName.trim() && !knownTypes.includes(newTypeName.trim())) {
      const updated = [...knownTypes, newTypeName.trim()].sort();
      setKnownTypes(updated);
      setNewTypeName("");
      
      // 同步到後端
      apiFetch(`${API_BASE}/api/known_types`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(updated)
      }).catch(e => console.error(e));
      
      showStatus("Added new custom type");
    }
  };

  const handleRemoveKnownType = (type) => {
    const updated = knownTypes.filter(t => t !== type);
    setKnownTypes(updated);
    
    apiFetch(`${API_BASE}/api/known_types`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(updated)
    }).catch(e => console.error(e));
  };

  // 授權尚未確認前顯示 loading，需要密碼但未登入時顯示登入畫面
  if (authRequired === null) {
    return <div className="flex h-screen w-screen items-center justify-center bg-[#2e3440] text-[#88c0d0] text-sm">Loading…</div>;
  }
  if (authRequired && !authed) {
    return <LoginScreen onSuccess={() => setAuthed(true)} />;
  }

  return (
    <div className={`flex h-screen w-screen overflow-hidden ${t.bg} ${t.text}`}>

      {/* 隱藏的檔案選取器，供匯入使用 */}
      <input
        ref={fileInputRef}
        type="file"
        accept=".md,.markdown,text/markdown,text/plain"
        onChange={onImportFileChange}
        className="hidden"
      />

      {/* 1. Navigation Rail (最左側動作列) */}
      <div className={`w-[70px] ${t.sidebar} flex flex-col items-center py-6 border-r ${t.border} justify-between z-10 shadow-2xl`}>
        <div className="flex flex-col items-center gap-6">
          <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-cyan-400 to-blue-600 flex items-center justify-center shadow-lg transform hover:scale-105 transition-all cursor-pointer">
            <FileCode className="w-6 h-6 text-white" />
          </div>

          <button onClick={handleImportFile} title="Import Markdown" className={`p-3 rounded-xl transition-all hover:bg-opacity-20 hover:bg-slate-300`}>
            <FolderPlus className="w-5 h-5" />
          </button>

          <button onClick={handleExportFile} title="Export Documentation (download zip)" className={`p-3 rounded-xl transition-all hover:bg-opacity-20 hover:bg-slate-300`}>
            <Download className="w-5 h-5" />
          </button>

          <button onClick={handleSaveProject} title="Save project to server" className={`p-3 rounded-xl transition-all hover:bg-opacity-20 hover:bg-slate-300`}>
            <Save className="w-5 h-5" />
          </button>

          <button onClick={handleOpenProjectModal} title="Open saved project" className={`p-3 rounded-xl transition-all hover:bg-opacity-20 hover:bg-slate-300`}>
            <FileCode className="w-5 h-5" />
          </button>

          <button onClick={handleCopyMarkdown} title="Copy Markdown" className={`p-3 rounded-xl transition-all hover:bg-opacity-20 hover:bg-slate-300`}>
            <Copy className="w-5 h-5" />
          </button>

          <button onClick={toggleTheme} title="Switch Theme" className={`p-3 rounded-xl transition-all hover:bg-opacity-20 hover:bg-slate-300`}>
            <Sun className="w-5 h-5" />
          </button>
        </div>

        <div className="flex flex-col items-center gap-6">
          <button onClick={detachPreview} title="Open Preview Window" className="p-3 rounded-xl transition-all hover:bg-opacity-20 hover:bg-slate-300">
            <Eye className="w-5 h-5" />
          </button>

          <button 
            onClick={() => setShowHelpModal(true)} 
            title="Open Help Guide" 
            className="p-3 rounded-xl text-slate-500 hover:text-slate-300 transition-all cursor-pointer hover:bg-opacity-20 hover:bg-slate-300"
          >
            <HelpCircle className="w-5 h-5" />
          </button>
        </div>
      </div>

      {/* 2. 主編輯區域 */}
      <div className="flex-1 flex flex-col h-full overflow-hidden">
        
        {/* 頂部標題與 API 標籤欄 */}
        <div className={`p-4 border-b ${t.border} flex items-center justify-between`}>
          <div className="flex items-center gap-4 flex-1 max-w-md">
            <span className="text-sm font-semibold opacity-70">Document:</span>
            <input 
              type="text" 
              value={docTitle} 
              onChange={(e) => setDocTitle(e.target.value)} 
              className={`px-3 py-1.5 rounded-lg border text-sm w-full outline-none focus:ring-1 focus:ring-cyan-500 transition-all ${t.input}`}
            />
          </div>
          
          <div className="flex items-center gap-2">
            {isDirty && (
              <div className="text-xs px-3 py-1.5 rounded-full flex items-center gap-1.5 border border-amber-500/40 bg-amber-500/10 text-amber-300" title="You have unsaved changes (auto-saved locally)">
                <span className="w-2 h-2 rounded-full bg-amber-400"></span>
                Unsaved
              </div>
            )}
            <div className={`text-xs px-3 py-1.5 rounded-full flex items-center gap-1.5 border ${
              statusType === "error"
                ? "border-red-500/40 bg-red-500/10 text-red-300"
                : "border-slate-700 bg-black bg-opacity-20 opacity-70"
            }`}>
              <span className={`w-2 h-2 rounded-full ${statusType === "error" ? "bg-red-400" : "bg-emerald-400 animate-pulse"}`}></span>
              {statusMessage}
            </div>
          </div>
        </div>

        {/* API Tab 列 (可拖曳排序) */}
        <div className={`flex items-center gap-1 px-4 border-b ${t.border} bg-black bg-opacity-10 overflow-x-auto select-none min-h-[44px]`}>
          <div className="flex items-center gap-1 flex-1 overflow-x-auto py-1">
            {apis.map((api, idx) => (
              <div
                key={idx}
                draggable
                onDragStart={(e) => dragStart(e, idx)}
                onDragEnter={(e) => dragEnter(e, idx)}
                onDragEnd={drop}
                onClick={() => setActiveTab(idx)}
                className={`px-4 py-1.5 rounded-t-lg text-xs font-semibold flex items-center gap-2 cursor-pointer transition-all shadow-sm ${
                  activeTab === idx ? t.tabActive : t.tabInactive
                }`}
              >
                <span>{idx + 1}. {api.name || "Unnamed"}</span>
                <button 
                  onClick={(e) => removeApi(idx, e)}
                  className="hover:text-red-400 p-0.5 rounded transition-colors"
                  title="Remove API"
                >
                  &times;
                </button>
              </div>
            ))}
            
            <button 
              onClick={addApi}
              className={`p-1.5 rounded-lg ml-2 hover:bg-slate-700 transition-colors flex items-center justify-center`}
              title="Add API"
            >
              <Plus className="w-4 h-4 text-cyan-400" />
            </button>
          </div>
        </div>

        {/* 主編輯表單與即時預覽 Split Pane */}
        <div className="flex-1 flex overflow-hidden">
          
          {/* 左半邊：結構化編輯器 */}
          {apis[activeTab] && (
            <div className="flex-1 overflow-y-auto p-6 space-y-6">
              
              {/* 基本資訊 */}
              <div className={`p-5 rounded-xl ${t.card} border ${t.border} space-y-4 shadow-md`}>
                <h3 className="text-sm font-bold border-l-4 border-cyan-400 pl-2 opacity-90 flex items-center gap-2">
                  <Settings className="w-4 h-4 text-cyan-400" /> API Basic Info
                </h3>
                
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="text-xs opacity-70 block mb-1">API Name</label>
                    <input 
                      type="text" 
                      value={apis[activeTab].name} 
                      onChange={(e) => updateApiField("name", e.target.value)} 
                      className={`w-full px-3 py-2 rounded-lg text-sm border outline-none ${t.input}`}
                    />
                  </div>
                  <div>
                    <label className="text-xs opacity-70 block mb-1">Category</label>
                    <input 
                      type="text" 
                      value={apis[activeTab].category} 
                      onChange={(e) => updateApiField("category", e.target.value)} 
                      className={`w-full px-3 py-2 rounded-lg text-sm border outline-none ${t.input}`}
                      list="categories-list"
                    />
                    <datalist id="categories-list">
                      <option value="System" />
                      <option value="Network" />
                      <option value="Device" />
                      <option value="Security" />
                    </datalist>
                  </div>
                </div>

                <div>
                  <div className="flex justify-between items-center mb-1">
                    <label className="text-xs opacity-70">C Prototype Signature</label>
                    <button 
                      onClick={handleParsePrototype}
                      className="text-xs text-cyan-400 hover:text-cyan-300 flex items-center gap-1 font-semibold"
                    >
                      <Code className="w-3 h-3" /> Auto Parse Prototype
                    </button>
                  </div>
                  <textarea 
                    ref={protoRef}
                    value={apis[activeTab].prototype} 
                    onChange={(e) => updateApiField("prototype", e.target.value)} 
                    placeholder="e.g. int add(int a, char *b);"
                    rows={2}
                    className={`w-full px-3 py-2 rounded-lg text-sm border outline-none font-mono resize-none overflow-hidden min-h-[48px] ${t.input}`}
                  />
                </div>

                <div>
                  <label className="text-xs opacity-70 block mb-1">Description (separate bullets with semicolon ';')</label>
                  <input 
                    type="text" 
                    value={apis[activeTab].description} 
                    onChange={(e) => updateApiField("description", e.target.value)} 
                    placeholder="e.g. Initialize device; return code"
                    className={`w-full px-3 py-2 rounded-lg text-sm border outline-none ${t.input}`}
                  />
                </div>
              </div>

              {/* 參數表格 */}
              <div className={`p-5 rounded-xl ${t.card} border ${t.border} space-y-4 shadow-md`}>
                <div className="flex justify-between items-center">
                  <h3 className="text-sm font-bold border-l-4 border-cyan-400 pl-2 opacity-90 flex items-center gap-2">
                    <ListPlus className="w-4 h-4 text-cyan-400" /> API Parameters
                  </h3>
                  <button 
                    onClick={addParamRow}
                    className={`px-3 py-1 text-xs rounded-lg flex items-center gap-1 transition-all ${t.accent}`}
                  >
                    <Plus className="w-3.5 h-3.5" /> Add Param
                  </button>
                </div>

                <div className="overflow-x-auto">
                  <table className="w-full text-xs text-left border-collapse">
                    <thead>
                      <tr className={`border-b ${t.border} opacity-70`}>
                        <th className="py-2 px-3 font-semibold">Parameter Name</th>
                        <th className="py-2 px-3 font-semibold">Description</th>
                        <th className="py-2 px-3 text-center w-16">Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      {apis[activeTab].parameters.map((p, pIdx) => (
                        <tr key={pIdx} className={`border-b ${t.border} hover:bg-black hover:bg-opacity-5`}>
                          <td className="p-2">
                            <input 
                              type="text" 
                              value={p.name} 
                              onChange={(e) => updateParamRow(pIdx, "name", e.target.value)} 
                              placeholder="arg_name"
                              className={`w-full px-2 py-1 rounded border outline-none font-mono ${t.input}`}
                            />
                          </td>
                          <td className="p-2">
                            <input 
                              type="text" 
                              value={p.desc} 
                              onChange={(e) => updateParamRow(pIdx, "desc", e.target.value)} 
                              placeholder="argument explanation"
                              className={`w-full px-2 py-1 rounded border outline-none ${t.input}`}
                            />
                          </td>
                          <td className="p-2 text-center">
                            <button 
                              onClick={() => removeParamRow(pIdx)}
                              className="text-red-400 hover:text-red-300 p-1"
                            >
                              <Trash2 className="w-4 h-4" />
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                  {apis[activeTab].parameters.length === 0 && (
                    <div className="text-center py-6 opacity-50">No parameters defined. Click "Add Param" or parse prototype.</div>
                  )}
                </div>
              </div>

              {/* 結構體列表 */}
              <div className="space-y-4">
                <div className="flex justify-between items-center">
                  <h3 className="text-sm font-bold opacity-80 flex items-center gap-2">
                    <span className="w-2 h-2 rounded-full bg-cyan-400"></span>
                    Structures ({apis[activeTab].structs.length})
                  </h3>
                  <button 
                    onClick={addStructBlock}
                    className={`px-3 py-1 text-xs rounded-lg flex items-center gap-1 transition-all ${t.secondary}`}
                  >
                    <Plus className="w-3.5 h-3.5" /> Add Struct Block
                  </button>
                </div>

                {apis[activeTab].structs.map((s, sIdx) => (
                  <div key={sIdx} className={`p-4 rounded-xl border ${t.border} ${t.cardHeader} space-y-4 shadow-sm`}>
                    <div className="flex justify-between items-center gap-4">
                      <div className="flex items-center gap-2 flex-1">
                        <span className="text-xs font-semibold opacity-70">Struct Name:</span>
                        <input 
                          type="text" 
                          value={s.name} 
                          onChange={(e) => updateStructName(sIdx, e.target.value)} 
                          className={`px-3 py-1 rounded border text-xs font-mono outline-none ${t.input}`}
                        />
                      </div>
                      
                      <div className="flex items-center gap-2">
                        <button 
                          onClick={() => openPasteModal('struct', sIdx)}
                          className={`px-2 py-1 text-xs rounded border ${t.border} ${t.secondary}`}
                        >
                          Paste C Code
                        </button>
                        <button 
                          onClick={() => addStructMemberRow(sIdx)}
                          className={`px-2 py-1 text-xs rounded ${t.accent}`}
                        >
                          Add Member
                        </button>
                        <button 
                          onClick={() => removeStructBlock(sIdx)}
                          className="text-red-400 hover:text-red-300 p-1"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>

                    <table className="w-full text-xs text-left">
                      <thead>
                        <tr className="border-b border-slate-700 opacity-70">
                          <th className="py-1 px-2">Member</th>
                          <th className="py-1 px-2">Type</th>
                          <th className="py-1 px-2">Desc.</th>
                          <th className="py-1 px-2 text-center w-12">Delete</th>
                        </tr>
                      </thead>
                      <tbody>
                        {s.members.map((m, mIdx) => (
                          <tr key={mIdx} className="border-b border-slate-700/50">
                            <td className="p-1">
                              <input 
                                type="text" 
                                value={m.name} 
                                onChange={(e) => updateStructMember(sIdx, mIdx, "name", e.target.value)} 
                                className={`w-full px-2 py-0.5 rounded border outline-none font-mono ${t.input}`}
                              />
                            </td>
                            <td className="p-1">
                              <TypeAutocompleteInput
                                value={m.type}
                                onChange={(val) => updateStructMember(sIdx, mIdx, "type", val)}
                                knownTypes={knownTypes}
                                themeClass={t.input}
                                placeholder="Type"
                                theme={t}
                              />
                            </td>
                            <td className="p-1">
                              <input 
                                type="text" 
                                value={m.desc} 
                                onChange={(e) => updateStructMember(sIdx, mIdx, "desc", e.target.value)} 
                                className={`w-full px-2 py-0.5 rounded border outline-none ${t.input}`}
                              />
                            </td>
                            <td className="p-1 text-center">
                              <button 
                                onClick={() => removeStructMember(sIdx, mIdx)}
                                className="text-red-400 hover:text-red-300"
                              >
                                &times;
                              </button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ))}
              </div>

              {/* 列舉列表 */}
              <div className="space-y-4">
                <div className="flex justify-between items-center">
                  <h3 className="text-sm font-bold opacity-80 flex items-center gap-2">
                    <span className="w-2 h-2 rounded-full bg-cyan-400"></span>
                    Enums ({apis[activeTab].enums.length})
                  </h3>
                  <button 
                    onClick={addEnumBlock}
                    className={`px-3 py-1 text-xs rounded-lg flex items-center gap-1 transition-all ${t.secondary}`}
                  >
                    <Plus className="w-3.5 h-3.5" /> Add Enum Block
                  </button>
                </div>

                {apis[activeTab].enums.map((e, eIdx) => (
                  <div key={eIdx} className={`p-4 rounded-xl border ${t.border} ${t.cardHeader} space-y-4 shadow-sm`}>
                    <div className="flex justify-between items-center gap-4">
                      <div className="flex items-center gap-2 flex-1">
                        <span className="text-xs font-semibold opacity-70">Enum Name:</span>
                        <input 
                          type="text" 
                          value={e.name} 
                          onChange={(e) => updateEnumName(eIdx, e.target.value)} 
                          className={`px-3 py-1 rounded border text-xs font-mono outline-none ${t.input}`}
                        />
                      </div>
                      
                      <div className="flex items-center gap-2">
                        <button 
                          onClick={() => openPasteModal('enum', eIdx)}
                          className={`px-2 py-1 text-xs rounded border ${t.border} ${t.secondary}`}
                        >
                          Paste C Code
                        </button>
                        <button 
                          onClick={() => addEnumMemberRow(eIdx)}
                          className={`px-2 py-1 text-xs rounded ${t.accent}`}
                        >
                          Add Member
                        </button>
                        <button 
                          onClick={() => removeEnumBlock(eIdx)}
                          className="text-red-400 hover:text-red-300 p-1"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>

                    <table className="w-full text-xs text-left">
                      <thead>
                        <tr className="border-b border-slate-700 opacity-70">
                          <th className="py-1 px-2">Name</th>
                          <th className="py-1 px-2">Value (Optional)</th>
                          <th className="py-1 px-2 text-center w-12">Delete</th>
                        </tr>
                      </thead>
                      <tbody>
                        {e.members.map((m, mIdx) => (
                          <tr key={mIdx} className="border-b border-slate-700/50">
                            <td className="p-1">
                              <input 
                                type="text" 
                                value={m.name} 
                                onChange={(e) => updateEnumMember(eIdx, mIdx, "name", e.target.value)} 
                                className={`w-full px-2 py-0.5 rounded border outline-none font-mono ${t.input}`}
                              />
                            </td>
                            <td className="p-1">
                              <input 
                                type="text" 
                                value={m.value} 
                                onChange={(e) => updateEnumMember(eIdx, mIdx, "value", e.target.value)} 
                                className={`w-full px-2 py-0.5 rounded border outline-none font-mono ${t.input}`}
                              />
                            </td>
                            <td className="p-1 text-center">
                              <button 
                                onClick={() => removeEnumMember(eIdx, mIdx)}
                                className="text-red-400 hover:text-red-300"
                              >
                                &times;
                              </button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ))}
              </div>

              {/* 檔案來源 */}
              <div className={`p-5 rounded-xl ${t.card} border ${t.border} space-y-2 shadow-md`}>
                <label className="text-xs font-bold block mb-1">Source / File Origin</label>
                <input 
                  type="text" 
                  value={apis[activeTab].source} 
                  onChange={(e) => updateApiField("source", e.target.value)} 
                  placeholder="e.g. core/driver/chbw_switch.c"
                  className={`w-full px-3 py-2 rounded-lg text-sm border outline-none font-mono ${t.input}`}
                />
              </div>

              {/* 已知型態管理 (全域) */}
              <div className={`p-5 rounded-xl bg-black bg-opacity-20 border ${t.border} space-y-4 shadow-sm`}>
                <h3 className="text-xs font-bold uppercase tracking-wider opacity-60">Global Custom Type Completion</h3>
                
                <div className="flex gap-2">
                  <input 
                    type="text" 
                    placeholder="New custom type..." 
                    value={newTypeName} 
                    onChange={(e) => setNewTypeName(e.target.value)} 
                    className={`px-3 py-1.5 rounded-lg text-xs border outline-none ${t.input}`}
                  />
                  <button 
                    onClick={handleAddKnownType}
                    className={`px-3 py-1.5 rounded-lg text-xs font-semibold ${t.secondary}`}
                  >
                    Add Type
                  </button>
                </div>

                <div className="flex flex-wrap gap-1.5">
                  {knownTypes.map((type, idx) => (
                    <span 
                      key={idx} 
                      className="px-2 py-0.5 rounded bg-slate-800 text-[10px] font-mono flex items-center gap-1 border border-slate-700"
                    >
                      {type}
                      <button 
                        onClick={() => handleRemoveKnownType(type)}
                        className="text-red-400 hover:text-red-200"
                      >
                        &times;
                      </button>
                    </span>
                  ))}
                  {knownTypes.length === 0 && <span className="text-xs opacity-40">No custom types defined yet.</span>}
                </div>

              </div>

            </div>
          )}

          {/* 右半邊：已移至獨立預覽視窗 */}

        </div>
      </div>

      {pasteModal.open && (
        <div className="fixed inset-0 bg-black bg-opacity-60 flex items-center justify-center z-50 backdrop-blur-sm">
          <div className={`w-[560px] max-w-[90vw] rounded-2xl border ${t.border} ${t.card} p-6 shadow-2xl space-y-4 text-left`}>
            <div className="flex items-center justify-between border-b border-slate-700 pb-3">
              <h3 className="text-base font-bold text-cyan-400 flex items-center gap-2">
                <Code className="w-5 h-5" /> Paste C {pasteModal.kind === "struct" ? "Struct" : "Enum"} Code
              </h3>
              <button onClick={closePasteModal} className="text-slate-400 hover:text-white text-sm font-bold cursor-pointer">✕</button>
            </div>
            <p className="text-xs opacity-60">
              貼上完整的 C {pasteModal.kind === "struct" ? "struct" : "enum"} 定義，系統會自動解析名稱與成員。
            </p>
            <textarea
              autoFocus
              value={pasteCode}
              onChange={(e) => setPasteCode(e.target.value)}
              onKeyDown={(e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) submitPaste(); }}
              rows={10}
              placeholder={pasteModal.kind === "struct"
                ? "struct Config {\n    uint32_t id;\n    int flags;\n};"
                : "enum State {\n    IDLE = 0,\n    RUNNING,\n};"}
              className={`w-full px-3 py-2 rounded-lg text-xs border outline-none font-mono resize-y ${t.input}`}
            />
            <div className="flex justify-end gap-2 pt-1">
              <button onClick={closePasteModal} className={`px-4 py-2 text-xs rounded-lg ${t.secondary}`}>Cancel</button>
              <button onClick={submitPaste} className={`px-4 py-2 text-xs rounded-lg font-semibold ${t.accent}`}>
                Parse (Ctrl+Enter)
              </button>
            </div>
          </div>
        </div>
      )}

      {showProjectModal && (
        <div className="fixed inset-0 bg-black bg-opacity-60 flex items-center justify-center z-50 backdrop-blur-sm">
          <div className={`w-[480px] max-h-[70vh] overflow-y-auto rounded-2xl border ${t.border} ${t.card} p-6 shadow-2xl space-y-4 text-left`}>
            <div className="flex items-center justify-between border-b border-slate-700 pb-3">
              <h3 className="text-base font-bold text-cyan-400 flex items-center gap-2">
                <FileCode className="w-5 h-5" /> Saved Projects
              </h3>
              <button onClick={() => setShowProjectModal(false)} className="text-slate-400 hover:text-white text-sm font-bold cursor-pointer">✕</button>
            </div>
            <div className="space-y-2">
              {projects.length === 0 && (
                <div className="text-center py-6 text-xs opacity-50">No saved projects yet. Use the Save button to store one.</div>
              )}
              {projects.map((p) => (
                <div
                  key={p.id}
                  onClick={() => handleLoadProject(p.id)}
                  className={`flex items-center justify-between px-3 py-2 rounded-lg border ${t.border} bg-black bg-opacity-20 hover:bg-opacity-40 cursor-pointer transition-all`}
                >
                  <div className="min-w-0">
                    <div className="text-sm font-semibold truncate">{p.name}</div>
                    <div className="text-[10px] opacity-50 truncate">{p.doc_title} · {p.updated_at}</div>
                  </div>
                  <button
                    onClick={(e) => handleDeleteProject(p.id, p.name, e)}
                    className="text-red-400 hover:text-red-300 p-1 shrink-0"
                    title="Delete project"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {showHelpModal && (
        <div className="fixed inset-0 bg-black bg-opacity-60 flex items-center justify-center z-50 animate-fadeIn backdrop-blur-sm">
          <div className={`w-[550px] max-h-[80vh] overflow-y-auto rounded-2xl border ${t.border} ${t.card} p-6 shadow-2xl space-y-6 select-text text-left`}>
            <div className="flex items-center justify-between border-b border-slate-700 pb-3">
              <h3 className="text-base font-bold text-cyan-400 flex items-center gap-2">
                <HelpCircle className="w-5 h-5" /> APIDocGenerator Guide & Shortcuts
              </h3>
              <button 
                onClick={() => setShowHelpModal(false)}
                className="text-slate-400 hover:text-white text-sm font-bold cursor-pointer"
              >
                ✕
              </button>
            </div>

            <div className="space-y-4 text-xs leading-relaxed text-slate-300">
              <div>
                <h4 className="font-bold text-slate-200 mb-1">🚀 快速上手</h4>
                <p>1. 點擊左側 <strong>Import</strong> 可讀入舊有 Markdown。在上方輸入 API Title。</p>
                <p>2. 在 C Prototype 貼上原型（如 <code>int init(int port);</code>），點擊 <strong>Auto Parse</strong> 自動擷取參數！</p>
                <p>3. 點擊左側 <strong>Export</strong> 即會於同目錄匯出成對應的 HTML 網頁與 Markdown 文件。</p>
              </div>

              <div className="border-t border-slate-700 pt-4">
                <h4 className="font-bold text-slate-200 mb-1">💡 編輯技巧</h4>
                <ul className="list-disc pl-4 space-y-1">
                  <li><strong>Description 欄位</strong>：使用分號 <code>;</code> 區隔，在匯出時會自動轉化為項目符號（Bulleted items）。</li>
                  <li><strong>已知型態管理</strong>：在右上方「已知型態」中新增類型（如 <code>MyStruct_t</code>），之後在參數與 Struct 編輯時便會出現於下拉選單中。</li>
                  <li><strong>結構與列舉</strong>：可隨意新增對應的 Struct 成員表格或是填寫 Enum 代碼，系統會為其自動生成對應的 Markdown 與漂亮的 HTML 表格。</li>
                </ul>
              </div>

              <div className="border-t border-slate-700 pt-4">
                <h4 className="font-bold text-slate-200 mb-1">🖥️ 獨立預覽視窗</h4>
                <p>點擊左側的 <strong>Eye (預覽)</strong> 圖示，可開啟獨立預覽。預覽支援三種模式切換：</p>
                <ul className="list-disc pl-4 space-y-1 mt-1">
                  <li><strong>Source</strong>：查看 API 生成的 Markdown 原始碼。</li>
                  <li><strong>Markdown Render</strong>：渲染為 Github 規格的文檔。</li>
                  <li><strong>Exported HTML</strong>：預覽 100% 最終匯出的帶側邊欄 HTML，可直接在視窗中測試點擊與搜尋。</li>
                </ul>
              </div>
            </div>

            <div className="flex justify-end pt-2 border-t border-slate-700">
              <button 
                onClick={() => setShowHelpModal(false)}
                className={`px-4 py-2 text-xs rounded-lg cursor-pointer ${t.accent}`}
              >
                Got it
              </button>
            </div>
          </div>
        </div>
      )}
      
    </div>
  );
}

export default App;
