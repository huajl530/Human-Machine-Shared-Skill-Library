@echo off
title ClawMini 终极指挥部 [单文件版]
setlocal enabledelayedexpansion

:: ==========================================
:: 【动态路径识别】
:: ==========================================
:: 获取当前批处理所在的文件夹绝对路径
set "WORK_DIR=%~dp0"

:: 移除路径末尾多余的斜杠
if "%WORK_DIR:~-1%"=="\" set "WORK_DIR=%WORK_DIR:~0,-1%"

:: ==========================================
:: 【检查环境】
:: ==========================================
cd /d "%WORK_DIR%"

if not exist "index.js" (
    echo ❌ 错误：在当前目录未找到 index.js
    echo 路径："%WORK_DIR%"
    pause
    exit
)

:: ==========================================
:: 【启动执行区】
:: ==========================================

echo 🚀 工作目录: "%WORK_DIR%"
echo 🚀 正在启动 Node.js 服务...
echo --------------------------------------------------

:: 直接在当前窗口运行，方便查看 Node 日志
:: 如果你安装了 Windows Terminal (wt)，它会自动美化窗口
where wt >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    :: 使用 Windows Terminal 启动，更美观且支持多标签
    wt -w 0 nt --title "ClawMini_Node" -d "%WORK_DIR%" cmd /k "node index.js"
	wt -w 0 nt --title "ClawMini_python" -d "%WORK_DIR%" cmd /k "python ai_tool.py"
) else (
    :: 如果没装 WT，则使用传统的 cmd 窗口启动
    start "ClawMini_Node" cmd /k "node index.js"
	start "ClawMini_Node" cmd /k "python ai_tool.py"
)

echo.
echo ✅ 指令已下达！Node.js 窗口已弹出。
echo --------------------------------------------------

:: 保持 3 秒后关闭本引导窗口
timeout /t 3
exit