@echo off
chcp 65001
echo ========================================================
echo       YOLO Crop Disease Detection System - 启动脚本
echo ========================================================
echo.

:: 1. 启动 Flask AI 服务
echo [1/3] 正在启动 Flask AI 服务 (Port 5000)...
start "Flask AI Service (Python)" cmd /k "cd yolo_cropDisease_detection_flask && python main.py"

:: 2. 启动 Vue 前端
echo [2/3] 正在启动 Vue 前端 (Port 5173)...
start "Vue Frontend (Node.js)" cmd /k "cd yolo_cropDisease_detection_vue && npm run dev"

:: 3. Spring Boot 需要在 IntelliJ IDEA 中手动启动
echo [3/3] Spring Boot 后端需要在 IntelliJ IDEA 中启动
echo.
echo ========================================================
echo              Flask 和 Vue 已启动
echo ========================================================
echo.
echo 已启动的服务：
echo   - Flask AI 服务 (Port 5000) ✓
echo   - Vue 前端 (Port 5173) ✓
echo.
echo 请手动启动 Spring Boot：
echo   1. 打开 IntelliJ IDEA
echo   2. 打开项目: yolo_cropDisease_detection_springboot
echo   3. 运行 Kcsj.java (Shift + F10)
echo.
echo 启动完成后访问: http://localhost:5173
echo 登录账号: admin / admin
echo.
pause
