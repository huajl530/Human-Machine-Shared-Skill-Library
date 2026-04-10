import express from 'express';
import fs from 'fs';
import path from 'path';
import { exec } from 'child_process';
import os from 'os';
import { fileURLToPath } from 'url';

// --- 路径自适应配置 ---
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const BASE_DIR = __dirname; 
const CONFIG_PATH = path.join(BASE_DIR, "config.json");

// 自动获取局域网 IP
const networkInterfaces = os.networkInterfaces();
const LOCAL_IP = Object.values(networkInterfaces).flat()
    .find(i => i.family === 'IPv4' && !i.internal)?.address || '127.0.0.1';

// 1. 初始化配置 (确保包含所有必要字段)
if (!fs.existsSync(CONFIG_PATH)) {
    const defaultConfig = {
        tg_id: "123456789",
        tg_token: "", 
        push_time: "08:35",
        commands: [
            {keyword: "画", script: "gemini_draw.py"},
            {keyword: "截图", script: "screen_shot.py"},
            {keyword: "搜索", script: "search_agent.py"}
        ]
    };
    fs.writeFileSync(CONFIG_PATH, JSON.stringify(defaultConfig, null, 2));
}

const app = express();
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use('/download', express.static(BASE_DIR));

// 2. 网页路由 (增加了 Token 管理界面)
app.get('/', (req, res) => {
    const config = JSON.parse(fs.readFileSync(CONFIG_PATH, 'utf8'));
    const files = fs.readdirSync(BASE_DIR)
        .filter(f => !['node_modules', '.git', 'package.json', 'package-lock.json', 'index.js', 'config.json'].includes(f))
        .sort((a, b) => fs.statSync(path.join(BASE_DIR, b)).mtimeMs - fs.statSync(path.join(BASE_DIR, a)).mtimeMs);

    res.send(`
        <body style="font-family:sans-serif; padding:20px; background:#f0f2f5;">
            <div style="max-width:1100px; margin:auto; background:white; padding:30px; border-radius:12px; box-shadow:0 2px 10px rgba(0,0,0,0.1);">
                <h2 style="color:#1a73e8;">🛡️ AI 办公调度中控台</h2>
                <p style="color:#666;">本机 IP: <b>${LOCAL_IP}</b> | 状态: <span style="color:green;">● 系统运行中</span></p>

                <form action="/save-all" method="POST">
                    <div style="display:grid; grid-template-columns: 1fr 1fr; gap:20px; margin-bottom:20px; background:#e8f0fe; padding:15px; border-radius:8px;">
                        <div>
                            <label><b>Telegram Bot Token:</b></label><br>
                            <input type="text" name="tg_token" value="${config.tg_token || ''}" placeholder="从 BotFather 获取的 Token" style="width:95%; padding:8px; margin-top:5px; border:1px solid #ccc;">
                        </div>
                        <div>
                            <label><b>您的 Telegram ID:</b></label><br>
                            <input type="text" name="tg_id" value="${config.tg_id || ''}" placeholder="例如: 123456789" style="width:95%; padding:8px; margin-top:5px; border:1px solid #ccc;">
                        </div>
                    </div>

                    <div style="display:grid; grid-template-columns: 1.5fr 1fr; gap:30px;">
                        <div>
                            <h3>⌨️ 指令管理</h3>
                            <table style="width:100%; border-collapse:collapse;">
                                <tr style="background:#eee;">
                                    <th style="padding:10px; text-align:left;">触发关键词</th>
                                    <th style="padding:10px; text-align:left;">对应 Python 脚本</th>
                                </tr>
                                ${config.commands.map((cmd, i) => `
                                <tr>
                                    <td><input type="text" name="keyword_${i}" value="${cmd.keyword}" style="width:90%; padding:8px; margin:2px 0;"></td>
                                    <td><input type="text" name="script_${i}" value="${cmd.script}" style="width:90%; padding:8px; margin:2px 0;"></td>
                                </tr>`).join('')}
                                <tr style="background:#fff9e6;">
                                    <td><input type="text" name="new_keyword" placeholder="添加新词..." style="width:90%; padding:8px;"></td>
                                    <td><input type="text" name="new_script" placeholder="新脚本.py" style="width:90%; padding:8px;"></td>
                                </tr>
                            </table>
                            <button type="submit" style="margin-top:15px; background:#1a73e8; color:white; border:none; padding:15px; border-radius:4px; cursor:pointer; width:100%; font-weight:bold; font-size:16px;">💾 保存所有配置并重启机器人</button>
                        </div>

                        <div style="border-left:1px solid #eee; padding-left:20px;">
                            <h3>📂 文件预览</h3>
                            <div style="height:400px; overflow-y:auto; font-size:13px; background:#fafafa; padding:10px; border:1px solid #eee;">
                                ${files.map(f => `<div style="padding:8px 0; border-bottom:1px solid #f0f0f0;">📄 <a href="/download/${f}" target="_blank" style="text-decoration:none; color:#1a73e8;">${f}</a></div>`).join('')}
                            </div>
                        </div>
                    </div>
                </form>
            </div>
        </body>
    `);
});

// 3. 统一保存路由
app.post('/save-all', (req, res) => {
    try {
        let newCommands = [];
        Object.keys(req.body).forEach(key => {
            if (key.startsWith('keyword_')) {
                const index = key.split('_')[1];
                const kw = req.body[`keyword_${index}`]?.trim();
                const sc = req.body[`script_${index}`]?.trim();
                if (kw && sc) newCommands.push({ keyword: kw, script: sc });
            }
        });
        if (req.body.new_keyword && req.body.new_script) {
            newCommands.push({ keyword: req.body.new_keyword.trim(), script: req.body.new_script.trim() });
        }

        const newConfig = {
            tg_id: req.body.tg_id.trim(),
            tg_token: req.body.tg_token.trim(),
            push_time: "08:35",
            commands: newCommands
        };

        fs.writeFileSync(CONFIG_PATH, JSON.stringify(newConfig, null, 2));
        console.log("✅ 配置已更新，机器人将自动重启...");
        res.redirect('/');
    } catch (err) {
        res.status(500).send("保存出错: " + err.message);
    }
});

app.listen(3000, '0.0.0.0', () => {
    console.log(`\n\x1b[32m[OK] 管理后台: http://${LOCAL_IP}:3000\x1b[0m`);
});

// 5. 机器人守护进程
const startBotProcess = () => {
    const pythonScript = path.join(BASE_DIR, 'mini_claw.py');
    const bot = exec(`python "${pythonScript}"`, { 
        cwd: BASE_DIR, 
        env: { ...process.env, PYTHONIOENCODING: "utf-8" } 
    });

    bot.stdout.on('data', (data) => console.log(`[Bot Log]: ${data.toString().trim()}`));
    bot.stderr.on('data', (data) => {
        const msg = data.toString().trim();
        if (msg.includes("Error") || msg.includes("Traceback")) console.error(`\x1b[31m[Bot Error]: ${msg}\x1b[0m`);
    });

    bot.on('exit', () => setTimeout(startBotProcess, 5000));
};

startBotProcess();