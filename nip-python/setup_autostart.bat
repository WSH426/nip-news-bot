@echo off
chcp 65001 >nul
echo ============================================
echo   NIP 新闻助手 - Windows 定时任务配置
echo ============================================
echo.
echo 此脚本将创建一个 Windows 定时任务，
echo 每天早上 7:30 自动抓取新闻并推送到飞书。
echo 无需打开任何窗口，电脑开机即可自动运行。
echo.

set PYTHON_PATH=C:\Users\华为\AppData\Local\Programs\Python\Python313\python.exe
set SCRIPT_PATH=%~dp0main.py

echo Python: %PYTHON_PATH%
echo Script: %SCRIPT_PATH%
echo.

:: Delete old task if exists
schtasks /delete /tn "NIP-NewsBot" /f 2>nul

:: Create new daily task at 7:30
schtasks /create ^
  /tn "NIP-NewsBot" ^
  /tr "\"%PYTHON_PATH%\" \"%SCRIPT_PATH%\" --now" ^
  /sc daily ^
  /st 07:30 ^
  /f

echo.
echo ============================================
echo   配置完成！
echo   每天早上 7:30 自动抓取新闻并推送到飞书
echo ============================================
echo.
echo 测试运行: 按任意键立即执行一次推送...
pause >nul
"%PYTHON_PATH%" "%SCRIPT_PATH%" --now
pause
