@echo off
title 人生模拟器
cd /d "%~dp0backend"
echo === 人生模拟器启动中 ===
echo 后端服务器启动中...
start /B pythonw -X utf8 app.py >nul 2>&1
timeout /t 4 /nobreak >nul
start "" http://localhost:3001
echo 游戏已启动！浏览器自动打开 http://localhost:3001
echo 可直接关闭此窗口
