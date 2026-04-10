import express from 'express';
import cookieParser from 'cookie-parser';
import fs from 'fs';
import path from 'path';
import { exec } from 'child_process';
import os from 'os';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const BASE_DIR = __dirname; 
const CONFIG_PATH = path.join(BASE_DIR, "config.json");

const networkInterfaces = os.networkInterfaces();
const LOCAL_IP = Object.values(networkInterfaces).flat()
    .find(i => i.family === 'IPv4' && !i.internal)?.address || '127.0.0.1';

const app = express();
const ADMIN_PASSWORD = "admin"; 

app.use(cookieParser('claw-mini-secret-key')); 
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

const auth = (req, res, next) => {
    const isLogin = req.signedCookies.isLogin === 'true' || req.cookies.isLogin === 'true';
    if (isLogin) { next(); } else {
        res.send(`
            <body style="font-family:sans-serif; display:flex; justify-content:center; align-items:center; height:100vh; background:#f0f2f5; margin:0;">
                <form action="/login" method="POST" style="background:white; padding:40px; border-radius:12px; box-shadow:0 4px 20px rgba(0,0,0,0.1); text-align:center;">
                    <h2 style="color:#1a73e8; margin-bottom:20px;">🛡️ AI 调度中控登录</h2>
                    <input type="password" name="pwd" placeholder="初始密码：admin" style="padding:12px; width:260px; border:1px solid #ddd; border-radius:6px; outline:none; font-size:16px;" autofocus>
                    <br><br>
                    <button type="submit" style="padding:12px 30px; background:#1a73e8; color:white; border:none; border-radius:6px; cursor:pointer; width:100%; font-size:16px; font-weight:bold;">进入系统</button>
                </form>
            </body>
        `);
    }
};

app.post('/login', (req, res) => {
    if (req.body.pwd === ADMIN_PASSWORD) {
        res.cookie('isLogin', 'true', { maxAge: 86400000 });
        res.redirect('/');
    } else { res.redirect('/?err=1'); }
});

app.get('/logout', (req, res) => { res.clearCookie('isLogin'); res.redirect('/'); });
app.use('/download', auth, express.static(BASE_DIR));

app.get('/', auth, (req, res) => {
    try {
        const config = JSON.parse(fs.readFileSync(CONFIG_PATH, 'utf8'));
        const files = fs.readdirSync(BASE_DIR)
            .filter(f => !['node_modules', '.git', 'package.json', 'package-lock.json', 'index.js', 'config.json'].includes(f))
            .sort((a, b) => fs.statSync(path.join(BASE_DIR, b)).mtimeMs - fs.statSync(path.join(BASE_DIR, a)).mtimeMs);

        res.send(`
            <body style="font-family:sans-serif; padding:20px; background:#f0f2f5;">
                <div style="max-width:1100px; margin:auto; background:white; padding:30px; border-radius:12px; box-shadow:0 2px 10px rgba(0,0,0,0.1);">
                    <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:2px solid #1a73e8; padding-bottom:15px; margin-bottom:20px;">
                        <h2 style="color:#1a73e8; margin:0;">🛡️ AI 办公调度中控台</h2>
                        <a href="/logout" style="text-decoration:none; color:#666; font-size:14px; border:1px solid #ccc; padding:5px 10px; border-radius:4px;">退出登录</a>
                    </div>

                    <form action="/save-all" method="POST">
                        <h3 style="color:#555;">🔑 API 密钥管理 (Gemini / 千问)</h3>
                        <div style="display:grid; grid-template-columns: 1fr 1fr; gap:20px; margin-bottom:20px; background:#eef6ff; padding:15px; border-radius:8px; border:1px solid #d0e3ff;">
                            <div>
                                <label style="font-size:13px;"><b>Gemini API Key:</b></label><br>
                                <input type="password" name="gemini_key" value="${config.gemini_key || ''}" style="width:95%; padding:8px; margin-top:5px; border:1px solid #ddd; border-radius:4px;" onfocus="this.type='text'" onblur="this.type='password'">
                            </div>
                            <div>
                                <label style="font-size:13px;"><b>千问 (DashScope) Key:</b></label><br>
                                <input type="password" name="qwen_key" value="${config.qwen_key || ''}" style="width:95%; padding:8px; margin-top:5px; border:1px solid #ddd; border-radius:4px;" onfocus="this.type='text'" onblur="this.type='password'">
                            </div>
                        </div>

                        <div style="display:grid; grid-template-columns: 1fr 1fr; gap:20px; margin-bottom:20px; background:#f8f9fa; padding:15px; border-radius:8px; border:1px solid #eee;">
                            <div>
                                <label style="font-size:13px;"><b>Telegram Bot Token:</b></label><br>
                                <input type="password" name="tg_token" value="${config.tg_token || ''}" style="width:95%; padding:8px; margin-top:5px; border:1px solid #ddd;" onfocus="this.type='text'" onblur="this.type='password'">
                            </div>
                            <div>
                                <label style="font-size:13px;"><b>您的 Telegram ID:</b></label><br>
                                <input type="text" name="tg_id" value="${config.tg_id || ''}" style="width:95%; padding:8px; margin-top:5px; border:1px solid #ddd;">
                            </div>
                        </div>

                        <div style="display:grid; grid-template-columns: 1.5fr 1fr; gap:30px;">
                            <div>
                                <h3>⌨️ 指令管理</h3>
                                <table style="width:100%; border-collapse:collapse;">
                                    <tr style="background:#eee;"><th style="padding:10px; text-align:left;">关键词</th><th style="padding:10px; text-align:left;">脚本名</th></tr>
                                    ${config.commands.map((cmd, i) => `
                                    <tr>
                                        <td><input type="text" name="keyword_${i}" value="${cmd.keyword}" style="width:90%; padding:8px; border:1px solid #eee;"></td>
                                        <td><input type="text" name="script_${i}" value="${cmd.script}" style="width:90%; padding:8px; border:1px solid #eee;"></td>
                                    </tr>`).join('')}
                                    <tr style="background:#fff9e6;">
                                        <td><input type="text" name="new_keyword" placeholder="加词"></td>
                                        <td><input type="text" name="new_script" placeholder="脚本.py"></td>
                                    </tr>
                                </table>
                                <button type="submit" style="margin-top:20px; background:#1a73e8; color:white; border:none; padding:15px; border-radius:6px; cursor:pointer; width:100%; font-weight:bold;">💾 保存配置并重启机器人</button>
                            </div>

                            <div style="border-left:1px solid #eee; padding-left:20px;">
                                <h3>📂 文件预览</h3>
                                <div style="height:380px; overflow-y:auto; background:#fafafa; padding:10px; border:1px solid #eee;">
                                    ${files.map(f => `<div style="padding:5px 0; border-bottom:1px solid #f0f0f0;">📄 <a href="/download/${f}" target="_blank">${f}</a></div>`).join('')}
                                </div>
                            </div>
                        </div>
                    </form>
                </div>
            </body>
        `);
    } catch (e) { res.send("读取失败"); }
});

app.post('/save-all', auth, (req, res) => {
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
        gemini_key: req.body.gemini_key.trim(),
        qwen_key: req.body.qwen_key.trim(),
        tg_id: req.body.tg_id.trim(),
        tg_token: req.body.tg_token.trim(),
        commands: newCommands
    };

    fs.writeFileSync(CONFIG_PATH, JSON.stringify(newConfig, null, 2));
    // 杀死当前 python 进程，守护进程会自动重启它
    exec('taskkill /F /IM python.exe', () => {
        console.log("♻️ 已清理旧进程，机器人即将读取新 API 配置重启...");
    });
    res.redirect('/');
});

let botProcess;
const startBotProcess = () => {
    const pythonScript = path.join(BASE_DIR, 'mini_claw.py');
    botProcess = exec(`python "${pythonScript}"`, { cwd: BASE_DIR });
    botProcess.stdout.on('data', (d) => console.log(`[Bot]: ${d}`));
    botProcess.on('exit', () => setTimeout(startBotProcess, 3000));
};

// ... 前面是你的 Express 代码 ...

app.listen(3000, '0.0.0.0', () => {
    const url = `http://127.0.0.1:3000`;
    console.log(`🚀 后台已启动: ${url}`);
    
    // 自动调用系统指令打开浏览器
    const startCommand = process.platform === 'win32' ? 'start' : process.platform === 'darwin' ? 'open' : 'xdg-open';
    exec(`${startCommand} ${url}`);

    startBotProcess(); 
});

// 彻底删除下面这几行 Python 代码，它们在 .js 文件里是语法错误：
// if __name__ == "__main__":
//     index_project()
//     ...