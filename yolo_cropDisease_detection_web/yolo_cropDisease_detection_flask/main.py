# -*- coding: utf-8 -*-
import json
import os
import subprocess
import cv2
import requests
import urllib.parse
import sys
import re
from flask import Flask, Response, request
from ultralytics import YOLO
from predict import predictImg
from flask_socketio import SocketIO, emit

# ==============================================================================
# MODULE 1: SYSTEM CORE & INITIALIZATION
# Responsible for environment setup, path configurations, and server startup.
# ==============================================================================

# 获取当前脚本所在目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 动态将 RAG 目录添加到系统路径
RAG_DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), 'RAG')
if RAG_DATA_DIR not in sys.path:
    sys.path.append(RAG_DATA_DIR)

from rag_service import RAGService

class VideoProcessingApp:
    def __init__(self, host='0.0.0.0', port=5000):
        """
        初始化系统核心组件
        :param host: 绑定的主机地址
        :param port: 运行端口，默认为 5000
        """
        self.app = Flask(__name__)
        self.socketio = SocketIO(self.app, cors_allowed_origins="*")
        self.host = host
        self.port = port
        self.rag_service = RAGService(BASE_DIR)
        self.setup_routes()
        self.data = {}
        self.paths = {
            'download': os.path.join(BASE_DIR, 'runs', 'video', 'download.mp4'),
            'output': os.path.join(BASE_DIR, 'runs', 'video', 'output.mp4'),
            'camera_output': os.path.join(BASE_DIR, 'runs', 'video', 'camera_output.avi'),
            'video_output': os.path.join(BASE_DIR, 'runs', 'video', 'camera_output.avi')
        }
        self.recording = False

    def setup_routes(self):
        """
        [MODULE 1] 路由配置中心
        统一管理系统所有的 API 端点，确保逻辑清晰且无路径冲突
        """
        # --- [DOMAIN: DETECTION] 图像/视频/摄像头检测相关接口 ---
        self.app.add_url_rule('/file_names', 'file_names', self.file_names, methods=['GET'])
        self.app.add_url_rule('/predictImg', 'predictImg', self.predictImg, methods=['POST'])
        self.app.add_url_rule('/predictVideo', 'predictVideo', self.predictVideo)
        self.app.add_url_rule('/predictCamera', 'predictCamera', self.predictCamera)
        self.app.add_url_rule('/stopCamera', 'stopCamera', self.stopCamera, methods=['GET'])
        
        # --- [DOMAIN: INTELLIGENCE] AI 智能咨询与报告接口 ---
        self.app.add_url_rule('/api/chat', 'chat', self.chat, methods=['POST'])
        
        # --- [DOMAIN: KNOWLEDGE] RAG 知识库与百科全书接口 ---
        self.app.add_url_rule('/api/rag/files', 'rag_files', self.get_rag_files, methods=['GET'])
        self.app.add_url_rule('/api/rag/content', 'rag_content', self.get_rag_content, methods=['GET'])
        self.app.add_url_rule('/api/rag/search', 'rag_search', self.get_rag_search, methods=['GET'])

        # --- [DOMAIN: REALTIME] WebSocket 实时通信事件 ---
        @self.socketio.on('connect')
        def handle_connect():
            print("WebSocket connected!")
            emit('message', {'data': 'WebSocket 服务已连接！'})

        @self.socketio.on('disconnect')
        def handle_disconnect():
            print("WebSocket disconnected!")

    def run(self):
        """启动 Flask 应用"""
        self.socketio.run(self.app, host=self.host, port=self.port, allow_unsafe_werkzeug=True)

# ==============================================================================
# MODULE 2: YOLO DETECTION & PREDICTION
# Core logic for handling image, video, and real-time camera inference.
# ==============================================================================

    def file_names(self):
        """
        [MODULE 2] 获取模型权重列表
        扫描 weights 目录并返回可供选择的 YOLO 模型文件
        """
        weights_dir = os.path.join(BASE_DIR, "weights")
        if not os.path.exists(weights_dir):
            os.makedirs(weights_dir)

        # 模型文件与中文标签的对应关系
        label_mapping = {
            "plantdoc_unified_29.pt": "29类全植物高阶百科模型 (全能)",
            "crop_12_unified.pt": "12类作物病害综合模型 (推荐)",
            "corn_best.pt": "玉米病害检测模型",
        }
        
        weight_items = []
        for name in self.get_file_names(weights_dir):
            if name.endswith('.pt'):
                label = label_mapping.get(name, name) # 如果不在映射中，使用原名
                weight_items.append({'value': name, 'label': label})
        
        return json.dumps({'weight_items': weight_items})

    def predictImg(self):
        """图片预测接口"""
        data = request.get_json()
        print(data)
        self.data.clear()
        self.data.update({
            "username": data['username'], "weight": data['weight'],
            "conf": data['conf'], "startTime": data['startTime'],
            "inputImg": data['inputImg'],
            "kind": data.get('kind', 'corn') if data.get('kind') else 'corn'
        })
        print(self.data)
        weights_path = os.path.join(BASE_DIR, 'weights', self.data["weight"])
        result_save_path = os.path.join(BASE_DIR, 'runs', 'result.jpg')

        # 确保 runs 目录存在
        os.makedirs(os.path.dirname(result_save_path), exist_ok=True)

        # 处理 conf 参数，防止 None 或无效值
        try:
            conf_val = float(self.data.get('conf'))
            if conf_val != conf_val: # Check for NaN
                conf_val = 0.25
        except (ValueError, TypeError):
            conf_val = 0.25
        self.data['conf'] = str(conf_val)
        
        # 修复：先下载图片到本地，避免 YOLO 模型处理包含中文的 URL 时报错
        local_input_path = os.path.join(BASE_DIR, 'runs', 'input.jpg')
        try:
            self.download(self.data["inputImg"], local_input_path)
            # 使用本地路径进行预测
            predict_img_path = local_input_path
        except Exception as e:
            print(f"下载输入图片失败: {e}")
            predict_img_path = self.data["inputImg"] # 回退到使用 URL

        predict = predictImg.ImagePredictor(weights_path=weights_path,
                                            img_path=predict_img_path, save_path=result_save_path, kind=self.data["kind"],
                                            conf=float(self.data["conf"]))
        # 执行预测
        results = predict.predict()
        uploadedUrl = self.upload(os.path.join(BASE_DIR, 'runs', 'result.jpg'))
        if results['labels'] != '预测失败':
            self.data["status"] = 200
            self.data["message"] = "预测成功"
            self.data["outImg"] = uploadedUrl
            self.data["allTime"] = results['allTime']
            self.data["confidence"] = json.dumps(results['confidences'])
            self.data["label"] = json.dumps(results['labels'])
        else:
            self.data["status"] = 400
            self.data["message"] = "该图片无法识别，请重新上传！"
        path = self.data["inputImg"].split('/')[-1]
        if os.path.exists('./' + path):
            os.remove('./' + path)
        return json.dumps(self.data, ensure_ascii=False)

    def predictVideo(self):
        """视频流处理接口"""
        self.data.clear()
        self.data.update({
            "username": request.args.get('username'), "weight": request.args.get('weight'),
            "conf": request.args.get('conf'), "startTime": request.args.get('startTime'),
            "inputVideo": request.args.get('inputVideo'),
            "kind": request.args.get('kind', 'corn') if request.args.get('kind') else 'corn'
        })
        
        # 处理 conf 参数，防止 NaN
        try:
            conf_val = float(self.data['conf'])
            if conf_val != conf_val: # Check for NaN
                conf_val = 0.5
        except (ValueError, TypeError):
            conf_val = 0.5
        self.data['conf'] = str(conf_val)

        self.download(self.data["inputVideo"], self.paths['download'])
        cap = cv2.VideoCapture(self.paths['download'])
        if not cap.isOpened():
            raise ValueError("无法打开视频文件")
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        print(fps)

        # 视频写入器
        video_writer = cv2.VideoWriter(
            self.paths['video_output'],
            cv2.VideoWriter_fourcc(*'XVID'),
            fps,
            (640, 480)
        )
        model = YOLO(os.path.join(BASE_DIR, 'weights', self.data["weight"]))

        def generate():
            try:
                while cap.isOpened():
                    ret, frame = cap.read()
                    if not ret:
                        break
                    frame = cv2.resize(frame, (640, 480))
                    results = model.predict(source=frame, conf=float(self.data['conf']), show=False)
                    processed_frame = results[0].plot()
                    video_writer.write(processed_frame)
                    _, jpeg = cv2.imencode('.jpg', processed_frame)
                    yield b'--frame\r\n' b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n'
            finally:
                self.cleanup_resources(cap, video_writer)
                self.socketio.emit('message', {'data': '处理完成，正在保存！'})
                for progress in self.convert_avi_to_mp4(self.paths['video_output']):
                    self.socketio.emit('progress', {'data': progress})
                uploadedUrl = self.upload(self.paths['output'])
                self.data["outVideo"] = uploadedUrl
                self.save_data(json.dumps(self.data), 'http://localhost:9999/videoRecords')
                self.cleanup_files([self.paths['download'], self.paths['output'], self.paths['video_output']])

        return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

    def predictCamera(self):
        """摄像头视频流处理接口"""
        self.data.clear()
        self.data.update({
            "username": request.args.get('username'), "weight": request.args.get('weight'),
            "kind": request.args.get('kind'),
            "conf": request.args.get('conf'), "startTime": request.args.get('startTime')
        })
        
        # 验证并设置默认值
        if not self.data.get('weight') or self.data['weight'] == '':
            self.data['weight'] = 'corn_best.pt'  # 默认使用玉米模型
        if not self.data.get('kind') or self.data['kind'] == '':
            self.data['kind'] = 'corn'  # 默认作物类型
        if not self.data.get('conf') or self.data['conf'] == '':
            self.data['conf'] = '0.25'  # 默认置信度
        
        # 处理 conf 参数，防止 NaN
        try:
            conf_val = float(self.data['conf'])
            if conf_val != conf_val:  # Check for NaN
                conf_val = 0.25
        except (ValueError, TypeError):
            conf_val = 0.25
        self.data['conf'] = str(conf_val)
        
        self.socketio.emit('message', {'data': '正在加载，请稍等！'})
        model = YOLO(os.path.join(BASE_DIR, 'weights', self.data["weight"]))
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        video_writer = cv2.VideoWriter(self.paths['camera_output'], cv2.VideoWriter_fourcc(*'XVID'), 20, (640, 480))
        self.recording = True

        def generate():
            try:
                while self.recording:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    results = model.predict(source=frame, imgsz=640, conf=float(self.data['conf']), show=False)
                    processed_frame = results[0].plot()
                    if self.recording and video_writer:
                        video_writer.write(processed_frame)
                    _, jpeg = cv2.imencode('.jpg', processed_frame)
                    yield b'--frame\r\n' b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n'
            finally:
                self.cleanup_resources(cap, video_writer)
                self.socketio.emit('message', {'data': '处理完成，正在保存！'})
                for progress in self.convert_avi_to_mp4(self.paths['camera_output']):
                    self.socketio.emit('progress', {'data': progress})
                uploadedUrl = self.upload(self.paths['output'])
                self.data["outVideo"] = uploadedUrl
                print(self.data)
                self.save_data(json.dumps(self.data), 'http://localhost:9999/cameraRecords')
                self.cleanup_files([self.paths['download'], self.paths['output'], self.paths['camera_output']])

        return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

    def stopCamera(self):
        """停止摄像头预测"""
        self.recording = False
        return json.dumps({"status": 200, "message": "预测成功", "code": 0})

# ==============================================================================
# MODULE 3: KNOWLEDGE BASE & RAG SERVICES
# Handling local encyclopedia browsing and context-aware knowledge retrieval.
# ==============================================================================

    def get_rag_files(self):
        """
        [MODULE 3] 获取百科分类列表
        调用 RAGService 扫描本地知识库目录并返回经过映射的作物分类
        """
        files = self.rag_service.list_categories()
        # 确保返回真正的 JSON 响应，防止前端解析失败
        return Response(json.dumps({"code": 0, "data": files}, ensure_ascii=False), mimetype='application/json')

    def get_rag_content(self):
        """获取 RAG 知识库文件详细内容"""
        filename = request.args.get('file')
        if not filename:
            return Response(json.dumps({"code": 400, "msg": "文件名不能为空"}), mimetype='application/json'), 400
        content = self.rag_service.get_content(filename)
        return Response(json.dumps({"code": 0, "data": content}, ensure_ascii=False), mimetype='application/json')

    def get_rag_search(self):
        """搜索 RAG 知识库内容"""
        query = request.args.get('query')
        if not query:
            return Response(json.dumps({"code": 400, "msg": "搜索内容不能为空"}), mimetype='application/json'), 400
        results = self.rag_service.search(query)
        return Response(json.dumps({"code": 0, "data": results}, ensure_ascii=False), mimetype='application/json')

    def _clean_ai_response(self, text):
        """
        深度清理 AI 输出中的垃圾字符、幻觉标签和重复信息
        """
        if not text:
            return ""
        
        # 1. 强力清理行首的角色标签和序号（如 "1 user", "user:", "assistant:", " 11 user" 等）
        # 匹配：行首（含空格）的 数字+user, user:, assistant:, system: 等
        text = re.sub(r'(?m)^\s*(\d+\s*user\s*|user\s*[:：]\s*|assistant\s*[:：]\s*|system\s*[:：]\s*)', '', text, flags=re.IGNORECASE)
        
        # 2. 清理重复的序号前缀和罗马数字干扰（如 "ii", "1特征", "建议1"）
        # 匹配：行首常见的垃圾模式
        text = re.sub(r'(?m)^\s*([iIvVxX]+\s*[:：]?\s+|建议\s*\d+\s*[:：]|特征\s*\d+\s*[:：]|\d+特征\s*[:：]|\d+[\.\、\s])', '', text, flags=re.IGNORECASE)
        
        # 3. 清理 AI 重复用户问题的行为
        text = re.sub(r'^我检测到.*?存在以下病害.*?[。！]', '', text.strip())
        
        # 4. 再次清理可能残余在行首的 "user" 单词（有些模型会单独输出它）
        text = re.sub(r'(?m)^\s*(user|assistant)\s*$', '', text, flags=re.IGNORECASE)
        
        return text.strip()

# ==============================================================================
# MODULE 4: AI INTELLIGENT EXPERT SUPPORT
# Integration with Large Language Models (LLM) for professional advice generation.
# ==============================================================================

    def chat(self):
        """
        [MODULE 4] 核心智能咨询接口
        综合 YOLO 识别结果与 RAG 检索内容，生成专业的农技专家报告
        """
        try:
            data = request.get_json()
            user_message = data.get('message', '')
            history = data.get('history', [])
            
            if not user_message:
                return json.dumps({"error": "消息不能为空"}), 400
            
            # 构建对话历史
            messages = []
            
            # 获取本地知识库内容
            rag_context = self.rag_service.search_as_text(user_message)
            
            # --- 全新重构的多模式专家提示词 ---
            # 自动检测是否为健康状态（根据前端传来的 prompt 关键词）
            is_healthy_request = "生长状态良好" in user_message or "健康" in user_message
            
            if is_healthy_request:
                system_content = """你现在是【农业科学院资深植保专家】。用户通过 YOLO AI 识别出植株目前处于【健康状态】。
请以此身份为用户提供一份专业的“科学养护及预防建议报告”。

### 报告必须严格遵循以下纯文本标题结构（严禁 Emoji）：
## 植株健康评估
(描述当前植株的健康状况及识别出的品种)

## 生长状态描述
(描述健康植株应具备的特征，如叶色、光泽等)

## 日常养护建议
(提供科学的浇水、肥料、光照等建议)

## 预防病害提示
(提醒在当前生长阶段需要重点预防的病害及征兆)

## 专家温馨贴士
(提供一条长久保持植株健康的专家建议)
"""
            else:
                system_content = """你现在是【农业科学院资深植保专家】。用户识别出植株已受病害侵染。
请以此身份为用户提供一份专业的“病害诊断及防治建议报告”。

### 核心原则：
1. 优先使用【本地专业知识参考】回复。如无匹配，请利用你的专业农技库背景补全。
2. 禁任何表情符号 (Emoji)。禁止输出回复序号、角色标签或任何元数据。

### 报告必须严格遵循以下纯文本标题结构（严禁 Emoji）：
## 专家诊断结果
(在这里简要描述识别出的病害名称及严重程度)

## 详细特征分析
(详细描述该病害在叶片、茎秆或果实上的具体特征)

## 综合防治方案
(提供具体的药剂推荐、物理或生物防治。参考本地库请标注 [参考本地知识库])

## 农事注意事项
(描述湿度、通风、清园等建议)

## 预防知识小贴士
(提供一条简单实用的预防措施)
"""

            if rag_context:
                system_content += f"\n\n【本地专业知识参考】\n{rag_context}\n"
            
            system_content += """
⚠️ 极其重要：直接从上面的 ## 标题开始你的回复。严禁包含任何前导字符、引言或“好的，我明白了”之类的话。"""
            
            messages.append({
                "role": "system",
                "content": system_content
            })
            
            # 添加历史对话
            for msg in history:
                messages.append({
                    "role": msg.get('role'),
                    "content": msg.get('content')
                })
            
            # 添加当前用户消息
            # 清理用户消息中的英文标签，只保留病害中文名称，减少模型混淆
            # 例如将 "Tomato leaf spot (番茄叶斑)" 提取为 "番茄叶斑"
            clean_user_message = re.sub(r'[a-zA-Z\s]+', '', user_message).replace('(', '').replace(')', '').replace('（', '').replace('）', '')
            
            messages.append({
                "role": "user",
                "content": clean_user_message
            })
            
            # 调用 AI API (硅基流动)
            api_key = "sk-rnunjzwyhvxnhfzikibmovbnrazhzhzwwiyxhugnuexiyncx"
            api_url = "https://api.siliconflow.cn/v1/chat/completions"
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            }
            
            payload = {
                "model": "Qwen/Qwen2.5-7B-Instruct",
                "messages": messages,
                "temperature": 0.5,           # 降低随机性，减少幻觉
                "max_tokens": 1000,
                "stop": ["\nuser", "\nUser", "\nassistant", "\nAssistant", "\nsystem"] # 强制停止符号
            }
            
            try:
                response = requests.post(api_url, headers=headers, json=payload, timeout=30)
                response.raise_for_status()
                
                result = response.json()
                reply = result['choices'][0]['message']['content']
                
                # 深度清理回复内容
                reply = self._clean_ai_response(reply)
                
                return json.dumps({"reply": reply}, ensure_ascii=False)
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 401:
                    print("AI API Key 已过期或无效")
                    return json.dumps({"reply": "🤖 抱歉，内置的 AI API Key 已过期。\n\n💡 请前往 main.py 更新您的 API Key，或者访问 https://github.com/chatanywhere/GPT_API_free 获取免费 Key。"}, ensure_ascii=False), 200
                raise e
        except requests.Timeout:
            return json.dumps({"error": "请求超时，请稍后再试"}), 504
        except requests.RequestException as e:
            print(f"AI API 调用失败: {e}")
            return json.dumps({"reply": "🤖 AI 服务连接失败，请检查网络设置。"}), 200
        except Exception as e:
            print(f"聊天处理错误: {e}")
            return json.dumps({"error": "处理消息时发生错误"}), 500


    def save_data(self, data, path):
        """将结果数据上传到服务器"""
        headers = {'Content-Type': 'application/json'}
        try:
            response = requests.post(path, data=data, headers=headers)
            print("记录上传成功！" if response.status_code == 200 else f"记录上传失败，状态码: {response.status_code}")
        except requests.RequestException as e:
            print(f"上传记录时发生错误: {str(e)}")

    def convert_avi_to_mp4(self, temp_output):
        """使用 FFmpeg 将 AVI 格式转换为 MP4 格式，并显示转换进度。"""
        ffmpeg_command = f"ffmpeg -i {temp_output} -vcodec libx264 {self.paths['output']} -y"
        process = subprocess.Popen(ffmpeg_command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   text=True)
        total_duration = self.get_video_duration(temp_output)

        for line in process.stderr:
            if "time=" in line:
                try:
                    time_str = line.split("time=")[1].split(" ")[0]
                    h, m, s = map(float, time_str.split(":"))
                    processed_time = h * 3600 + m * 60 + s
                    if total_duration > 0:
                        progress = (processed_time / total_duration) * 100
                        yield progress
                except Exception as e:
                    print(f"解析进度时发生错误: {e}")

        process.wait()
        yield 100

    def get_video_duration(self, path):
        """获取视频总时长（秒）"""
        try:
            cap = cv2.VideoCapture(path)
            if not cap.isOpened():
                return 0
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            cap.release()
            return total_frames / fps if fps > 0 else 0
        except Exception:
            return 0

    def get_file_names(self, directory):
        """获取指定文件夹中的所有文件名"""
        try:
            return [file for file in os.listdir(directory) if os.path.isfile(os.path.join(directory, file))]
        except Exception as e:
            print(f"发生错误: {e}")
            return []

    def upload(self, out_path):
        """上传处理后的图片或视频文件到远程服务器"""
        upload_url = "http://localhost:9999/files/upload"
        try:
            with open(out_path, 'rb') as file:
                files = {'file': (os.path.basename(out_path), file)}
                response = requests.post(upload_url, files=files)
                if response.status_code == 200:
                    print("文件上传成功！")
                    return response.json()['data']
                else:
                    print("文件上传失败！")
        except Exception as e:
            print(f"上传文件时发生错误: {str(e)}")

    def download(self, url, save_path):
        """下载文件并保存到指定路径，支持包含中文的 URL"""
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        try:
            # 修复：处理 URL 中的非 ASCII 字符（如中文文件名）
            url_parts = list(urllib.parse.urlparse(url))
            url_parts[2] = urllib.parse.quote(url_parts[2])
            safe_url = urllib.parse.urlunparse(url_parts)
            
            with requests.get(safe_url, stream=True) as response:
                response.raise_for_status()
                with open(save_path, 'wb') as file:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            file.write(chunk)
            print(f"文件已成功下载并保存到 {save_path}")
        except requests.RequestException as e:
            print(f"下载失败: {e}")

    def cleanup_files(self, file_paths):
        """清理文件"""
        for path in file_paths:
            if os.path.exists(path):
                os.remove(path)

    def cleanup_resources(self, cap, video_writer):
        """释放资源"""
        if cap.isOpened():
            cap.release()
        if video_writer is not None:
            video_writer.release()
        cv2.destroyAllWindows()


# 启动应用
if __name__ == '__main__':
    video_app = VideoProcessingApp()
    video_app.run()
