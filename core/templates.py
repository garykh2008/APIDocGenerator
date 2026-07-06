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
        .filter-select {{ background: #334155; border: 1px solid #475569; border-radius: 6px; color: white; padding: 10px 12px; margin: 0 20px 20px 20px; outline: none; transition: border-color 0.2s; appearance: none; -webkit-appearance: none; -moz-appearance: none; }}
        .filter-select:focus {{ border-color: #3182ce; }}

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
        <select id="categoryFilter" class="filter-select">
            <option value="">All Categories</option>
        </select>
        <select id="sourceFilter" class="filter-select">
            <option value="">All Sources</option>
        </select>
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

        // Filtering
        const searchInput = document.getElementById('searchInput');
        const categoryFilter = document.getElementById('categoryFilter');
        const sourceFilter = document.getElementById('sourceFilter');
        const links = document.querySelectorAll('#sidebar-links a');

        // Populate dropdowns based on available links
        const categories = new Set();
        const sources = new Set();
        links.forEach(link => {{
            if (link.dataset.category) categories.add(link.dataset.category);
            if (link.dataset.source) sources.add(link.dataset.source);
        }});

        categories.forEach(cat => {{
            const opt = document.createElement('option');
            opt.value = cat;
            opt.textContent = cat;
            categoryFilter.appendChild(opt);
        }});

        sources.forEach(src => {{
            const opt = document.createElement('option');
            opt.value = src;
            opt.textContent = src;
            sourceFilter.appendChild(opt);
        }});

        function applyFilters() {{
            const searchVal = searchInput.value.toLowerCase();
            const catVal = categoryFilter.value;
            const srcVal = sourceFilter.value;

            links.forEach(link => {{
                const text = link.textContent.toLowerCase();
                const linkCat = link.dataset.category || "";
                const linkSrc = link.dataset.source || "";

                const matchesSearch = text.includes(searchVal);
                const matchesCat = (catVal === "") || (linkCat === catVal);
                const matchesSrc = (srcVal === "") || (linkSrc === srcVal);

                if (matchesSearch && matchesCat && matchesSrc) {{
                    link.style.display = 'block';
                }} else {{
                    link.style.display = 'none';
                }}
            }});
        }}

        searchInput.addEventListener('input', applyFilters);
        categoryFilter.addEventListener('change', applyFilters);
        sourceFilter.addEventListener('change', applyFilters);

        // Prevent default hash navigation and use smooth scroll
        // This avoids webview triggering reload on parent frame when hash changes inside iframe
        document.querySelectorAll('#sidebar-links a').forEach(link => {{
            link.addEventListener('click', (e) => {{
                e.preventDefault();
                const targetId = link.getAttribute('href').substring(1);
                const targetSec = document.getElementById(targetId);
                if (targetSec) {{
                    targetSec.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
                }}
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
