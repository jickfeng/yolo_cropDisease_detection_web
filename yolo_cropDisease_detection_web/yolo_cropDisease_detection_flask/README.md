# 🤖 YOLO 作物病害检测 - AI 服务

基于 **Flask + YOLOv11** 的深度学习推理服务，提供图片、视频和实时摄像头的病害检测功能。

![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)
![Flask](https://img.shields.io/badge/flask-3.0-green.svg)
![YOLOv11](https://img.shields.io/badge/YOLO-v11-brightgreen.svg)
![Ultralytics](https://img.shields.io/badge/ultralytics-8.3%2B-orange.svg)

---

## ✨ 主要功能

| 功能 | 描述 |
|------|------|
| 🖼️ 图片检测 | 单张图片病害识别，返回病害类型和置信度 |
| 🎥 视频检测 | 视频文件批量检测，生成标注结果视频 |
| 📹 摄像头检测 | 实时摄像头监测，即时显示检测结果 |
| 🤖 AI 助手 | 智能问答，自动生成病害防治建议 |
| 🔄 WebSocket | 实时进度推送，视频处理进度同步 |

---

## 🌾 支持的作物模型

| 模型文件 | 作物类型 | 可检测病害 |
|---------|---------|-----------|
| `corn_best.pt` | 🌽 玉米 | 疫病、锈病等 |
| `mixed_best.pt` | 🧺 多种作物 | 豆类、草莓、番茄混合识别 |
| `plantdoc_best.pt` | 📖 植物百科 | 29类植物及病害综合分析 |
| `strawberry_best.pt` | 🍓 草莓 | 角斑病、炭疽病、灰霉病等 |
| `tomato_best.pt` | 🍅 番茄 | 晚疫病、潜叶病等 |

---

## 🚀 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

国内镜像加速：
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 启动服务

```bash
python main.py
```

服务将在 `http://localhost:5000` 启动。

---

## 📡 API 接口

### 获取模型列表
```http
GET /file_names
```

### 图片检测
```http
POST /predictImg
Content-Type: application/json

{
  "username": "admin",
  "weight": "corn_best.pt",
  "conf": "0.45",
  "startTime": "2025-01-14 10:00:00",
  "inputImg": "http://...",
  "kind": "corn"
}
```

### 视频检测
```http
GET /predictVideo?username=admin&weight=corn_best.pt&conf=0.45&...
```

### 摄像头检测
```http
GET /predictCamera?username=admin&weight=corn_best.pt&conf=0.45&...
```

### AI 聊天
```http
POST /api/chat
Content-Type: application/json

{
  "message": "玉米疫病如何防治？",
  "history": []
}
```

---

## 🛠️ 技术栈

- **Flask 3.0** - Web 框架
- **YOLOv11 (Ultralytics 8.3+)** - 目标检测模型
- **OpenCV 4.8** - 图像处理
- **Flask-SocketIO** - WebSocket 支持
- **FFmpeg** - 视频格式转换

---

## ⚙️ 配置说明

### 模型文件
将训练好的 YOLO 模型文件 (.pt) 放入 `weights/` 目录，系统会自动识别。

### 输出路径
| 类型 | 路径 |
|------|------|
| 图片结果 | `./runs/result.jpg` |
| 视频结果 | `./runs/video/output.mp4` |
| 临时文件 | `./runs/video/` |

---

## ⚠️ 注意事项

1. **FFmpeg**: 视频处理需要安装 FFmpeg 并添加到系统 PATH
2. **磁盘空间**: 视频处理需要足够的临时存储空间
3. **GPU 加速**: 推荐使用 NVIDIA GPU + CUDA 加速推理
4. **摄像头**: 摄像头检测需要连接摄像头设备

---
---

## 📝 许可证

MIT License
