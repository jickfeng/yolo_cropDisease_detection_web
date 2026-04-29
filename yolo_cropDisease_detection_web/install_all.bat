@echo off
chcp 65001
echo.
echo ============================================================
echo     YOLO 作物病害智能检测系统 - 一键安装脚本
echo ============================================================
echo.

:: 检查 Python
echo [1/4] 检查 Python 环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未检测到 Python，请先安装 Python 3.8 或更高版本
    echo    下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VER=%%i
echo ✓ Python 已安装: %PYTHON_VER%

:: 检查 Node.js
echo.
echo [2/4] 检查 Node.js 环境...
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未检测到 Node.js，请先安装 Node.js 16 或更高版本
    echo    下载地址: https://nodejs.org/
    pause
    exit /b 1
)
for /f "tokens=1" %%i in ('node --version 2^>^&1') do set NODE_VER=%%i
echo ✓ Node.js 已安装: %NODE_VER%

:: 安装 Python 依赖
echo.
echo [3/4] 安装 Python 依赖 (Flask AI 服务)...
echo     正在安装，请稍候...
cd yolo_cropDisease_detection_flask
pip install -r requirements.txt -q
if errorlevel 1 (
    echo ❌ Python 依赖安装失败，请检查网络连接
    pause
    exit /b 1
)
echo ✓ Python 依赖安装完成
cd ..

:: 安装 Node.js 依赖
echo.
echo [4/4] 安装 Node.js 依赖 (Vue 前端)...
echo     正在安装，请稍候（首次安装可能需要几分钟）...
cd yolo_cropDisease_detection_vue
call npm install --silent
if errorlevel 1 (
    echo ❌ Node.js 依赖安装失败，请检查网络连接
    pause
    exit /b 1
)
echo ✓ Node.js 依赖安装完成
cd ..

echo.
echo ============================================================
echo                    安装完成！
echo ============================================================
echo.
echo ⚠️  重要提示：
echo.
echo 1. 数据库配置（如需登录功能）：
echo    - 安装 MySQL 5.7+
echo    - 创建数据库: CREATE DATABASE cropdisease;
echo    - 导入数据: SOURCE database/cropdisease.sql;
echo    - 修改配置: yolo_cropDisease_detection_springboot\src\main\resources\application.properties
echo.
echo 2. 启动项目：
echo    - 双击运行 run_all.bat
echo    - 或分别启动 Flask 和 Vue
echo.
echo 3. 访问地址: http://localhost:5173
echo    登录账号: admin / admin
echo.
pause
