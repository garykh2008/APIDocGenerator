import re

def parse_prototype(txt: str) -> list:
    """
    解析 C 函式原型中的參數名稱。
    例如: int add(int a, char *b); -> [{"name": "a", "desc": ""}, {"name": "b", "desc": ""}]
    """
    txt = txt.strip()
    match = re.search(r'\((.*)\)', txt, re.DOTALL)
    res = []
    if match:
        params_raw = match.group(1).split(',')
        for p in params_raw:
            p = p.strip()
            if not p or p == "void":
                continue
            # Basic heuristic: last word is the name
            parts = p.split()
            name = parts[-1].strip('*').strip()
            res.append({"name": name, "desc": ""})
    return res

def parse_struct(code: str) -> dict:
    """
    解析 C Struct 程式碼，提取結構名稱與成員。
    """
    if not code.strip():
        return {"name": "", "members": []}

    # Detect struct name
    struct_name = ""
    name_match = re.search(r'(?:typedef\s+)?struct\s+([a-zA-Z0-9_]+)', code)
    if name_match:
        struct_name = name_match.group(1)
    else:
        name_match = re.search(r'\}\s*([a-zA-Z0-9_]+)\s*;', code)
        if name_match:
            struct_name = name_match.group(1)

    members = []
    lines = code.split('\n')
    for line in lines:
        line = line.strip()
        if not line or line.startswith('{') or line.startswith('}') or line.startswith('struct') or line.startswith('typedef'):
            continue

        desc_raw = ""
        if '//' in line:
            parts = line.split('//', 1)
            line = parts[0].strip()
            desc_raw = parts[1].strip()
        elif '/*' in line:
            parts = line.split('/*', 1)
            line = parts[0].strip()
            desc_raw = parts[1].split('*/')[0].strip() if '*/' in parts[1] else parts[1].strip()

        # Match: type name;
        match = re.match(r'^(.*?)\s+([*]*[a-zA-Z0-9_\[\]]+)\s*;?$', line)
        if match:
            t = match.group(1).strip()
            n = match.group(2).strip()

            # Normalize pointer attached to name instead of type
            if n.startswith('*'):
                t += ' *'
                n = n.lstrip('*').strip()

            members.append({
                "name": n,
                "type": t,
                "desc": desc_raw
            })

    return {"name": struct_name, "members": members}

def parse_enum(code: str) -> dict:
    """
    解析 C Enum 程式碼，提取列舉名稱與成員。
    """
    if not code.strip():
        return {"name": "", "members": []}

    # Detect enum name
    enum_name = ""
    name_match = re.search(r'(?:typedef\s+)?enum\s+([a-zA-Z0-9_]+)', code)
    if name_match:
        enum_name = name_match.group(1)
    else:
        name_match = re.search(r'\}\s*([a-zA-Z0-9_]+)\s*;', code)
        if name_match:
            enum_name = name_match.group(1)

    members = []
    lines = code.split('\n')
    for line in lines:
        line = line.strip()
        if not line or line.startswith('{') or line.startswith('}') or line.startswith('enum') or line.startswith('typedef'):
            continue

        if '//' in line:
            line = line.split('//')[0].strip()
        if '/*' in line:
            line = line.split('/*')[0].strip()

        # Strip trailing comma
        line = line.rstrip(',').strip()
        if not line:
            continue

        # Check if it has a value assignment
        if '=' in line:
            parts = line.split('=', 1)
            n = parts[0].strip()
            v = parts[1].strip()
        else:
            n = line.strip()
            v = ""

        if n:
            # Prevent capture of 'enum' keywords
            if n not in ["enum", enum_name.split()[-1] if enum_name else ""]:
                members.append({
                    "name": n,
                    "value": v
                })

    return {"name": enum_name, "members": members}

def parse_markdown(content: str) -> dict:
    """
    解析 Markdown 文件，還原為結構化的 API 資料。
    """
    # Extract Document Title (H1)
    doc_title = "API Definition"
    h1_match = re.search(r'^#\s+(.+)', content, re.MULTILINE)
    if h1_match:
        doc_title = h1_match.group(1).strip()

    cat_map = []
    for cat_m in re.finditer(r'^##\s+(.+)', content, re.MULTILINE):
        cname = cat_m.group(1).strip()
        if "API List" not in cname:
            cat_map.append((cat_m.start(), cname))

    apis = []
    api_matches = list(re.finditer(r'###\s+(?:\d+\.\s+)?(.+)', content))
    for i, m in enumerate(api_matches):
        api_name = m.group(1).strip()
        start = m.end()
        end = api_matches[i+1].start() if i+1 < len(api_matches) else len(content)

        next_h2 = re.search(r'^##\s+', content[start:end], re.MULTILINE)
        if next_h2:
            end = start + next_h2.start()

        sec_body = content[start:end]
        category = ""
        for cs, cn in reversed(cat_map):
            if cs < m.start():
                category = cn
                break

        def extract_block(header_kw):
            lines = sec_body.split('\n')
            capturing, block_lines = False, []
            stops = ["PROTOTYPE", "DESCRIPTION", "DESCIPTION", "PARAMETERS", "STRUCTURES AND ENUMS", "SOURCE"]
            for line in lines:
                stripped = line.strip()
                if stripped.startswith('*'):
                    h_part = stripped[1:].strip().upper()
                    if any(s == h_part or s in h_part for s in stops):
                        if capturing:
                            break
                        if header_kw.upper() in h_part:
                            capturing = True
                            continue
                if capturing:
                    block_lines.append(line)

            raw_text = '\n'.join(block_lines).strip('\n')
            if not raw_text:
                return ""
            content_lines = raw_text.split('\n')
            min_indent = 999
            for l in content_lines:
                if l.strip():
                    indent = len(l) - len(l.lstrip())
                    if indent < min_indent:
                        min_indent = indent
            if min_indent == 999:
                min_indent = 0
            return '\n'.join(l[min_indent:] if len(l) >= min_indent else l.lstrip() for l in content_lines).strip()

        # Parse Fields
        prototype = re.sub(r'^```c\s*\n|```\s*$', '', extract_block("Prototype"), flags=re.MULTILINE).strip()
        
        desc_text = extract_block("Desc")
        bullets = re.findall(r'^[ \t]*\*[ \t]+(.*)', desc_text, re.MULTILINE)
        description = "; ".join([b.strip() for b in bullets]) if bullets else desc_text.strip()
        
        p_raw = extract_block("Parameters")
        parameters = []
        for pl in re.findall(r'^[ \t]*\*[ \t]+`(.+?)`[ \t]*-[ \t]*(.*)', p_raw, re.MULTILINE):
            parameters.append({
                "name": pl[0].strip(),
                "desc": pl[1].strip()
            })

        source = extract_block("Source").replace("* ", "").strip()
        
        se_raw = extract_block("Structures and Enums")
        structs = []
        for tm in re.finditer(r'(?:^|\n)\s*\*\s+(struct\s+\w+)[\s\S]+?(\| Member[\s\S]+?)(?=\n\s*\*|$)', "\n"+se_raw):
            s_name = tm.group(1).strip()
            s_members = []
            for row in tm.group(2).strip().split("\n"):
                if "----" in row or "Member" in row:
                    continue
                cols = [c.strip().strip("`") for c in row.strip().strip("|").split("|")]
                if len(cols) >= 3:
                    s_members.append({
                        "name": cols[0],
                        "type": cols[1],
                        "desc": cols[2]
                    })
            structs.append({
                "name": s_name,
                "members": s_members
            })

        enums = []
        for em in re.finditer(r'(?:^|\n)\s*\*\s+(enum\s+\w+)[\s\S]+?```c\n([\s\S]+?)\n\s*```', "\n"+se_raw):
            e_name = em.group(1).strip()
            e_members = []
            for mb_line in em.group(2).strip().split('\n'):
                mb_match = re.search(r'(\w+)(?:\s*=\s*(.+))?,?', mb_line.strip())
                if mb_match:
                    m_name, m_val = mb_match.group(1), mb_match.group(2)
                    if m_name not in ["enum", em.group(1).split()[-1]]:
                        e_members.append({
                            "name": m_name,
                            "value": m_val.strip().rstrip(',') if m_val else ""
                        })
            enums.append({
                "name": e_name,
                "members": e_members
            })

        apis.append({
            "name": api_name,
            "category": category,
            "prototype": prototype,
            "description": description,
            "parameters": parameters,
            "source": source,
            "structs": structs,
            "enums": enums
        })

    return {"doc_title": doc_title, "apis": apis}
