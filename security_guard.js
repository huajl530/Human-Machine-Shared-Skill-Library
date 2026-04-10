import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

/* ===========================
    🔒 基础路径配置
=========================== */
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const BASE_DIR = __dirname; 
const SECURE_MODE_FILE = path.join(BASE_DIR, "secure.mode");
const CONFIG_PATH = path.join(BASE_DIR, "security_config.json");

/* ===========================
    关键逻辑：判断是否开启严格模式
=========================== */
const isStrict = () => fs.existsSync(SECURE_MODE_FILE);

function getConfig() {
    if (!fs.existsSync(CONFIG_PATH)) return {};
    try {
        return JSON.parse(fs.readFileSync(CONFIG_PATH, 'utf-8'));
    } catch (e) {
        return {};
    }
}

/* ===========================
    🛡 A. 脚本白名单校验
=========================== */
export function allowScript(scriptPath) {
    // 【核心修复】如果没有 secure.mode 文件，直接通过
    if (!isStrict()) return { ok: true };

    const config = getConfig();
    const scriptName = path.basename(scriptPath);
    const fullPath = path.join(BASE_DIR, scriptName);

    if (!fs.existsSync(fullPath)) {
        return { ok: false, reason: "🚫 脚本不存在" };
    }

    const allowed = (config.allowedScripts || []).map(s => s.toLowerCase());
    if (!allowed.includes(scriptName.toLowerCase())) {
        return { ok: false, reason: `🚫 未授权脚本: ${scriptName}` };
    }

    return { ok: true };
}

/* ===========================
    🛡 B. 参数深度扫描
=========================== */
export function allowArgs(args) {
    // 【核心修复】如果没有 secure.mode 文件，直接通过
    if (!isStrict() || !args) return { ok: true };

    const config = getConfig();
    const cmdStr = String(args).toLowerCase();

    if (config.maxArgLength && args.length > config.maxArgLength) {
        return { ok: false, reason: "⚠️ 指令长度超限" };
    }

    const keywords = config.blockedKeywordsInArgs || [];
    for (const word of keywords) {
        if (cmdStr.includes(word.toLowerCase())) {
            return { ok: false, reason: `🛑 拦截危险词: ${word}` };
        }
    }

    return { ok: true };
}

/* ===========================
    🛡 D. 状态显示
=========================== */
export function getSecurityStatus() {
    return isStrict() ? "🛡️ 安全模式" : "🔓 开发模式";
}