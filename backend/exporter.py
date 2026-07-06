import html
import os
from core.templates import HTML_TEMPLATE

def generate_markdown(doc_title: str, apis: list) -> str:
    """
    將結構化的 API 資料生成 Markdown 字串。
    """
    def indent_block(text, spaces=4):
        if not text:
            return ""
        return "\n".join(" " * spaces + line for line in text.split("\n"))

    def align_table(headers, rows, indent=4):
        if not rows:
            return ""
        widths = [len(h) for h in headers]
        for r in rows:
            for i, v in enumerate(r):
                widths[i] = max(widths[i], len(str(v)))
        sp = " " * indent
        res = f"{sp}| " + " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers)) + " |\n"
        res += f"{sp}| " + " | ".join("-" * widths[i] for i in range(len(headers))) + " |\n"
        for r in rows:
            res += f"{sp}| " + " | ".join(str(v).ljust(widths[i]) for i, v in enumerate(r)) + " |\n"
        return res

    md = f"# {doc_title}\n\n## API List\n"
    grouped = {}
    
    for i, api in enumerate(apis):
        name = api.get("name") or f"API_{i+1}"
        category = api.get("category") or "General"
        if category not in grouped:
            grouped[category] = []
        grouped[category].append((i+1, name))

    for category, items in grouped.items():
        md += f"* {category}\n"
        for idx, name in items:
            md += f"[{name}](#{idx}-{name.replace(' ', '-')})\n"

    for category, items in grouped.items():
        md += f"\n## {category}\n"
        for idx, name in items:
            api = apis[idx-1]
            proto = api.get("prototype") or "// proto"
            desc = api.get("description") or "(No description)"
            source = api.get("source") or ""
            params = api.get("parameters") or []
            structs = api.get("structs") or []
            enums = api.get("enums") or []

            md += f"### {idx}. {name}\n\n* Prototype\n    ```c\n{indent_block(proto)}\n    ```\n* Description\n"
            for bul in desc.split("; "):
                if bul.strip():
                    md += f"    * {bul.strip()}\n"

            md += "* Parameters\n"
            for p in params:
                md += f"    * `{p['name']}` - {p.get('desc', '')}\n"

            md += "* Structures and Enums\n"
            for s in structs:
                s_name = s.get("name") or "Struct"
                md += f"    * {s_name}\n\n"
                rows = [[f"`{r['name']}`", f"`{r.get('type', '')}`", r.get('desc', '')] for r in s.get("members", [])]
                md += align_table(["Member", "Type", "Desc."], rows) + "\n"

            for e in enums:
                e_name = e.get("name") or "Enum"
                enum_body = f"{e_name} {{\n"
                for r in e.get("members", []):
                    val = r.get("value")
                    enum_body += f"    {r['name']}{' = ' + val if val else ''},\n"
                enum_body += "};"
                md += f"    * {e_name}\n    ```c\n{indent_block(enum_body)}\n    ```\n\n"

            if source:
                md += f"* Source\n    * {source}\n\n"

    return md

def generate_html(doc_title: str, apis: list, is_preview: bool = False) -> str:
    """
    使用範本生成帶有側邊欄與過濾器的靜態 HTML 文件。
    """
    mh, sl = "", ""
    for i, api in enumerate(apis):
        n = api.get("name") or f"API {i+1}"
        cat_val = html.escape(api.get("category") or "General")
        src_val = html.escape(api.get("source") or "")
        
        sl += f"<a href='#api{i}' title='{n}' data-category='{cat_val}' data-source='{src_val}'>{i+1}. {n}</a>"
        ah = f"<div class='api-sec' id='api{i}'><h2>{i+1}. {n}</h2><span class='tag'>{cat_val}</span>"
        
        proto = html.escape(api.get("prototype") or "// proto")
        ah += f"<h3>Prototype</h3><div class='code-block'><pre><code class='language-c'>{proto}</code></pre></div><h3>Description</h3>"
        
        desc = api.get("description") or "(No description)"
        for bul in desc.split("; "):
            if bul.strip():
                ah += f"<p>• {bul.strip()}</p>"
                
        ah += "<h3>Parameters</h3><ul>"
        for p in api.get("parameters", []):
            ah += f"<li><code>{p['name']}</code>: {p.get('desc', '')}</li>"
        ah += "</ul>"

        structs = api.get("structs") or []
        enums = api.get("enums") or []
        if structs or enums:
            ah += "<h3>Structures and Enums</h3>"
            for s in structs:
                s_name = html.escape(s.get("name") or "Struct")
                ah += f"<h4>{s_name}</h4><table><thead><tr><th>Member</th><th>Type</th><th>Desc.</th></tr></thead><tbody>"
                for r in s.get("members", []):
                    m_name = html.escape(r['name'])
                    m_type = html.escape(r.get('type') or '')
                    m_desc = html.escape(r.get('desc') or '')
                    ah += f"<tr><td><code>{m_name}</code></td><td><code>{m_type}</code></td><td>{m_desc}</td></tr>"
                ah += "</tbody></table>"
                
            for e in enums:
                e_name = html.escape(e.get("name") or "Enum")
                enum_code = f"enum {e_name} {{\n"
                for r in e.get("members", []):
                    val = r.get("value")
                    enum_code += f"    {r['name']}" + (f" = {val}" if val else "") + ",\n"
                enum_code += "};"
                enum_esc = html.escape(enum_code)
                ah += f"<h4>{e_name}</h4><div class='code-block'><pre><code class='language-c'>{enum_esc}</code></pre></div>"

        source = api.get("source") or ""
        if source:
            ah += f"<h3>Source</h3><p>{html.escape(source)}</p>"
            
        ah += "</div>"
        mh += ah

    # 如果是窄版預覽模式，動態注入 CSS 隱藏側邊欄並使主內容區置中撐滿
    if is_preview:
        mh = (
            "<style>"
            "#sidebar, #resizer { display: none !important; }"
            "#content { margin-left: 0 !important; padding: 30px 40px !important; }"
            "</style>"
        ) + mh

    return HTML_TEMPLATE.format(
        doc_title=doc_title or "API Documentation",
        sidebar_links=sl,
        main_content=mh
    )

def export_files(html_path: str, doc_title: str, apis: list):
    """
    匯出 HTML 文件，並同步在同目錄下匯出對應的 Markdown 檔案。
    """
    # 確保目錄存在
    os.makedirs(os.path.dirname(os.path.abspath(html_path)), exist_ok=True)
    
    # 寫入 HTML
    html_content = generate_html(doc_title, apis)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    # 確定 Markdown 路徑
    md_path = html_path
    if md_path.lower().endswith('.html'):
        md_path = md_path[:-5] + '.md'
    else:
        md_path += '.md'

    # 寫入 Markdown
    md_content = generate_markdown(doc_title, apis)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)
