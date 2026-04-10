# -*- coding: utf-8 -*-
import os, re, webbrowser, shutil
import tkinter as tk
from tkinter import filedialog
from flask import Flask, request, jsonify, render_template_string
from litellm import completion

# ======================== 1. 核心配置 ========================
# 在这里填写你的 API Key
os.environ["DASHSCOPE_API_KEY"] = "你的_SK_密钥填写在这里"
MODEL_NAME = "dashscope/qwen3.5-plus-2026-02-15" 

app = Flask(__name__)
PROJECT_ROOT = os.path.realpath(os.getcwd()) 
PROJECT_CACHE = {"files": {}}
CHAT_CONTEXT = [] 

def index_project():
    global PROJECT_CACHE
    PROJECT_CACHE = {"files": {}}
    for base, _, files in os.walk(PROJECT_ROOT):
        if any(x in base for x in ['.git', 'node_modules', '__pycache__', '.venv']): continue
        for f in files:
            if f.endswith((".py", ".js", ".html", ".css", ".json", ".md", ".txt")):
                rel = os.path.relpath(os.path.join(base, f), PROJECT_ROOT).replace("\\", "/")
                PROJECT_CACHE["files"][rel] = True

# ======================== 前端界面 ========================

HTML_IDE = r'''
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Mini Cursor Pro v6.1 (Undo Support)</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.34.1/min/vs/loader.min.js"></script>
    <style>
        :root { --sidebar-bg: #252526; --editor-bg: #1e1e1e; --accent: #007acc; --border: #333; --danger: #d9534f; }
        body { margin: 0; display: flex; height: 100vh; background: var(--editor-bg); color: #ccc; font-family: 'Segoe UI', sans-serif; overflow: hidden; position: relative;}
        
        #sidebar, #ai-chat { transition: width 0.3s ease; background: var(--sidebar-bg); display: flex; flex-direction: column; flex-shrink: 0; z-index: 10; }
        #sidebar { width: 220px; border-right: 1px solid var(--border); }
        #ai-chat { width: 400px; border-left: 1px solid var(--border); }
        .collapsed { width: 0 !important; min-width: 0 !important; overflow: hidden; border: none !important; }
        
        .restore-btn {
            position: absolute; top: 50%; transform: translateY(-50%);
            width: 16px; height: 80px; background: var(--accent);
            display: flex; align-items: center; justify-content: center;
            cursor: pointer; z-index: 100; border-radius: 0 4px 4px 0;
            opacity: 0; transition: opacity 0.3s; pointer-events: none; color: white;
        }
        .show-restore { opacity: 0.6; pointer-events: auto; }
        
        #editor-container { flex: 1; display: flex; flex-direction: column; min-width: 0; }
        .header { padding: 10px 15px; font-size: 11px; font-weight: bold; color: #888; border-bottom: 1px solid var(--border); display: flex; justify-content: space-between; align-items: center; white-space: nowrap; }
        .toggle-btn { cursor: pointer; color: var(--accent); padding: 5px; margin-left: 8px; }
        
        #file-tree { overflow-y: auto; flex: 1; padding: 5px 0; }
        .tree-item { padding: 6px 15px; cursor: pointer; font-size: 12px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; display: flex; align-items: center; gap: 8px; border-left: 3px solid transparent;}
        .tree-item.active { background: #37373d; border-left-color: var(--accent); color: #fff; }
        
        #monaco-diff-editor { flex: 1; }
        #chat-content { flex: 1; overflow-y: auto; padding: 15px; background: var(--editor-bg); scroll-behavior: smooth; }
        .ai-msg { background: #2d2d30; padding: 12px; border-radius: 6px; margin-bottom: 15px; border: 1px solid var(--border); line-height: 1.5; font-size: 13px; }
        .user-msg { color: var(--accent); text-align: right; margin: 10px 0; font-size: 12px; font-weight: bold; }
        .apply-btn { background: #28a745; color: white; border: none; padding: 10px; cursor: pointer; width: 100%; font-weight: bold; margin-top: 5px; }
        
        #input-box { padding: 15px; background: var(--sidebar-bg); border-top: 1px solid var(--border); }
        textarea { width: 100%; height: 80px; background: #3c3c3c; color: white; border: 1px solid #555; border-radius: 4px; padding: 8px; resize: none; outline: none; }
        #send-btn { width: 100%; margin-top: 8px; padding: 10px; background: var(--accent); color: white; border: none; border-radius: 4px; cursor: pointer; font-weight: bold; }
        
        /* 撤回按钮样式 */
        .undo-btn { color: var(--danger); cursor: pointer; margin-right: 15px; font-size: 14px; display: none; }
    </style>
</head>
<body>
    <div id="restore-left" class="restore-btn" onclick="toggleSidebar('sidebar')"><i class="fas fa-angle-right"></i></div>
    <div id="restore-right" class="restore-btn" onclick="toggleSidebar('ai-chat')"><i class="fas fa-angle-left"></i></div>

    <div id="sidebar">
        <div class="header">
            <span>EXPLORER</span>
            <div>
                <i class="fas fa-folder-plus" style="cursor:pointer;color:var(--accent)" onclick="changeWorkspace()"></i>
                <i class="fas fa-angle-double-left toggle-btn" onclick="toggleSidebar('sidebar')"></i>
            </div>
        </div>
        <div id="file-tree"></div>
    </div>

    <div id="editor-container">
        <div class="header" style="background: #2d2d2d;">
            <span><i class="fas fa-history"></i> <span id="path-display">Select file</span></span>
            <div>
                <i class="fas fa-undo undo-btn" id="undo-btn" title="撤回上次保存" onclick="undoLastSave()"></i>
                <i class="fas fa-save" id="save-btn" style="cursor:pointer;color:var(--accent)" title="保存到文件" onclick="manualSaveModified()"></i>
            </div>
        </div>
        <div id="monaco-diff-editor"></div>
    </div>

    <div id="ai-chat">
        <div class="header">
            <i class="fas fa-angle-double-right toggle-btn" onclick="toggleSidebar('ai-chat')" style="margin-left:0; margin-right:8px;"></i>
            <span>AI COMPOSER v6.1</span>
            <i class="fas fa-broom" onclick="clearChat()" style="cursor:pointer; margin-left: auto;"></i>
        </div>
        <div id="chat-content"></div>
        <div id="input-box">
            <textarea id="ai-input" placeholder="输入需求..."></textarea>
            <button onclick="askAI()" id="send-btn">生成修改建议</button>
        </div>
    </div>

    <script>
        let diffEditor, originalModel, modifiedModel;
        let currentFile = "";
        window._tempCode = ""; 

        require.config({ paths: { vs: 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.34.1/min/vs' }});
        require(['vs/editor/editor.main'], function() {
            diffEditor = monaco.editor.createDiffEditor(document.getElementById('monaco-diff-editor'), {
                theme: 'vs-dark', automaticLayout: true, fontSize: 13, minimap: { enabled: false }
            });
        });

        function toggleSidebar(id) {
            const el = document.getElementById(id);
            const isCollapsed = el.classList.toggle('collapsed');
            const restoreBtn = id === 'sidebar' ? document.getElementById('restore-left') : document.getElementById('restore-right');
            if (isCollapsed) restoreBtn.classList.add('show-restore');
            else restoreBtn.classList.remove('show-restore');
            setTimeout(() => { if(diffEditor) diffEditor.layout(); }, 350);
        }

        async function init() {
            const res = await fetch('/files');
            const data = await res.json();
            document.getElementById('file-tree').innerHTML = Object.keys(data.files).map(rel => `
                <div class="tree-item" id="item-${rel}" onclick="loadDiff('${rel}')"><i class="far fa-file"></i> ${rel}</div>
            `).join('');
        }

        async function loadDiff(rel) {
            document.querySelectorAll('.tree-item').forEach(el => el.classList.remove('active'));
            document.getElementById(`item-${rel}`)?.classList.add('active');
            currentFile = rel;
            document.getElementById('path-display').innerText = rel;
            const res = await fetch('/read?path=' + encodeURIComponent(rel));
            const data = await res.json();
            
            // 检查是否有备份，显示撤回按钮
            document.getElementById('undo-btn').style.display = data.has_backup ? 'inline-block' : 'none';

            const ext = rel.split('.').pop();
            const langMap = { 'py':'python', 'js':'javascript', 'html':'html', 'css':'css', 'json':'json' };
            const lang = langMap[ext] || 'text';
            originalModel = monaco.editor.createModel(data.content, lang);
            modifiedModel = monaco.editor.createModel(data.content, lang);
            diffEditor.setModel({ original: originalModel, modified: modifiedModel });
        }

        async function askAI() {
            const input = document.getElementById('ai-input');
            const chat = document.getElementById('chat-content');
            if(!input.value || !currentFile) { alert("请选择文件并输入需求"); return; }
            const userText = input.value;
            chat.innerHTML += `<div class="user-msg">${userText}</div>`;
            input.value = "";
            document.getElementById('send-btn').disabled = true;
            try {
                const res = await fetch('/ask_ai', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({path: currentFile, instruction: userText})
                });
                const data = await res.json();
                window._tempCode = data.new_code;
                let html = `<div class="ai-msg">${data.explanation.replace(/\n/g, '<br>')}`;
                if(data.new_code) html += `<button class="apply-btn" onclick="applyPreview()">预览修改差异</button>`;
                html += `</div>`;
                chat.innerHTML += html;
            } catch (e) { chat.innerHTML += `<div class="ai-msg">错误: ${e}</div>`; }
            document.getElementById('send-btn').disabled = false;
            chat.scrollTop = chat.scrollHeight;
        }

        function applyPreview() { if(window._tempCode && modifiedModel) modifiedModel.setValue(window._tempCode); }

        async function manualSaveModified() {
            if(!currentFile || !modifiedModel) return;
            const content = modifiedModel.getValue();
            const res = await fetch('/save', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({path: currentFile, content: content})
            });
            const data = await res.json();
            originalModel.setValue(content);
            document.getElementById('undo-btn').style.display = 'inline-block';
            alert("保存成功！已自动创建备份。");
        }

        async function undoLastSave() {
            if(!currentFile || !confirm("确定要撤回到保存前的状态吗？")) return;
            const res = await fetch('/undo', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({path: currentFile})
            });
            const data = await res.json();
            if(data.status === 'ok') {
                loadDiff(currentFile);
                alert("已成功恢复备份！");
            } else {
                alert("未找到可恢复的备份。");
            }
        }

        async function changeWorkspace() {
            const res = await fetch('/change_workspace', { method: 'POST' });
            const data = await res.json();
            if (data.status === "success") init();
        }

        async function clearChat() {
            await fetch('/clear_chat', {method: 'POST'});
            document.getElementById('chat-content').innerHTML = "";
        }
        init();
    </script>
</body>
</html>
'''

# ======================== 后端逻辑 ========================

@app.route("/")
def index(): return render_template_string(HTML_IDE)

@app.route("/files")
def list_files(): return jsonify(PROJECT_CACHE)

@app.route("/read")
def read_file():
    path = request.args.get('path')
    abs_path = os.path.join(PROJECT_ROOT, path)
    backup_path = abs_path + ".bak"
    with open(abs_path, 'r', encoding='utf-8') as f:
        return jsonify({
            "content": f.read(),
            "has_backup": os.path.exists(backup_path)
        })

@app.route("/save", methods=["POST"])
def save_file():
    data = request.json
    abs_path = os.path.join(PROJECT_ROOT, data["path"])
    # 保存前先备份旧版本
    if os.path.exists(abs_path):
        shutil.copy2(abs_path, abs_path + ".bak")
    with open(abs_path, 'w', encoding='utf-8') as f:
        f.write(data["content"])
    return jsonify({"status": "ok"})

@app.route("/undo", methods=["POST"])
def undo_file():
    data = request.json
    abs_path = os.path.join(PROJECT_ROOT, data["path"])
    backup_path = abs_path + ".bak"
    if os.path.exists(backup_path):
        shutil.move(backup_path, abs_path) # 把备份覆盖回来
        return jsonify({"status": "ok"})
    return jsonify({"status": "error"})

@app.route("/change_workspace", methods=["POST"])
def change_workspace():
    global PROJECT_ROOT
    root = tk.Tk(); root.withdraw(); root.attributes('-topmost', True)
    folder = filedialog.askdirectory(initialdir=PROJECT_ROOT)
    root.destroy()
    if folder:
        PROJECT_ROOT = os.path.realpath(folder)
        index_project()
        return jsonify({"status": "success"})
    return jsonify({"status": "cancel"})

@app.route("/clear_chat", methods=["POST"])
def clear_chat():
    global CHAT_CONTEXT
    CHAT_CONTEXT = []
    return jsonify({"status": "ok"})

@app.route("/ask_ai", methods=["POST"])
def ask_ai():
    global CHAT_CONTEXT
    try:
        data = request.json
        path, instruction = data.get("path"), data.get("instruction")
        abs_path = os.path.join(PROJECT_ROOT, path)
        with open(abs_path, 'r', encoding='utf-8') as f:
            original_content = f.read()

        if not CHAT_CONTEXT:
            CHAT_CONTEXT.append({"role": "system", "content": "你是一个资深 IDE 助手。修改代码并返回包含全量代码的 Markdown 块。"})

        prompt = f"文件: {path}\n当前代码:\n```\n{original_content}\n```\n需求: {instruction}"
        CHAT_CONTEXT.append({"role": "user", "content": prompt})
        
        resp = completion(model=MODEL_NAME, messages=CHAT_CONTEXT[-6:], temperature=0.1)
        full_reply = resp.choices[0].message.content
        CHAT_CONTEXT.append({"role": "assistant", "content": full_reply})

        code_match = re.search(r"```(?:\w+)?\n([\s\S]*?)\n```", full_reply)
        new_code = code_match.group(1).strip() if code_match else None
        
        return jsonify({
            "explanation": re.sub(r"```[\s\S]*?```", "【修改建议已生成】", full_reply),
            "new_code": new_code
        })
    except Exception as e:
        return jsonify({"explanation": f"API 错误: {str(e)}", "new_code": None})

if __name__ == "__main__":
    index_project()
    print(f"🚀 Mini Cursor v6.1 运行中... 模型: {MODEL_NAME}")
    webbrowser.open("http://127.0.0.1:8000")
    app.run(port=8000)