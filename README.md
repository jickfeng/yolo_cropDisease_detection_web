# 🌾 YOLO 作物病害智能检测系统

基于深度学习 **YOLOv11** 的作物病害智能识别系统，集成了 Flask AI 推理服务、Vue 3 前端界面和 Spring Boot 后端管理。

![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)
![Vue](https://img.shields.io/badge/vue-3.x-green.svg)
![YOLOv11](https://img.shields.io/badge/YOLO-v11-brightgreen.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## 🚀 快速启动

本项目提供了一键安装和启动脚本，方便快速部署。

### 1. 自动安装依赖
双击运行根目录下的脚本：
> **`install_all.bat`**

此脚本会自动检测环境并安装：
- Flask AI 服务所需的 Python 依赖
- Vue 前端所需的 Node.js 依赖

### 2. 启动系统
双击运行根目录下的脚本：
> **`run_all.bat`**

此脚本会同时启动：
- 🤖 Flask AI 推理服务 (端口 5000)
- 🖥️ Vue 前端界面 (端口 5173)

启动后访问：[http://localhost:5173](http://localhost:5173)

---

## 📂 项目结构

```
yolo_cropDisease_detection_web/
├── install_all.bat                  # 一键安装脚本
├── run_all.bat                      # 一键启动脚本
├── docs/                            # 文档目录
│   └── 部署指南.md                  # 详细环境配置和部署说明
├── database/                        # 数据库目录
│   └── cropdisease.sql              # SQL 初始化文件
├── yolo_cropDisease_detection_flask/    # AI 服务 (Python + YOLOv11)
├── yolo_cropDisease_detection_vue/      # 前端 (Vue 3 + Vite)
└── yolo_cropDisease_detection_springboot/ # 后端 (Spring Boot，可选)
```

---

## ✨ 核心功能

- **📸 多模态检测**：支持图片、上传视频、实时摄像头三种检测方式
- **🌽 多作物支持**：内置玉米、水稻、草莓、番茄等多种作物病害模型
- **🤖 AI 智能助手**：检测后自动生成病害防治建议，支持多轮对话
- **📊 实时分析**：WebSocket 实时推送视频处理进度

## 📚 详细文档

更多关于环境配置、数据库设置、常见问题解决（如端口占用、版本冲突等），请查看：

👉 [**详细部署指南**](docs/部署指南.md)

---

## 👤 默认账号

- **管理员**：`admin` / `admin`
- **普通用户**：`123` / `123`
