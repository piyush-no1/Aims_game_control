@echo off
title Hand Tracking Game Controller
echo ==================================================
echo         Hand-Tracking Game Controller Launcher
echo ==================================================
echo.
echo Launching the application...
echo (Ensure your webcam is connected and not in use by other apps)
echo.
python "%~dp0hand_game_controller\main.py"
if %errorlevel% neq 0 (
    echo.
    echo [Error] The application terminated with error code %errorlevel%.
    echo Please verify that all dependencies are installed.
    pause
)
