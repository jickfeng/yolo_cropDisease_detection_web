# -*- coding: utf-8 -*-

import json
import time
import torch
from ultralytics import YOLO

# 修复 PyTorch 2.6+ 的 weights_only 问题
# 保存原始的 torch.load 函数
_original_torch_load = torch.load

# 创建新的 torch.load 函数，默认 weights_only=False
def _patched_torch_load(f, map_location=None, pickle_module=None, **kwargs):
    # 如果没有明确指定 weights_only，则设置为 False
    if 'weights_only' not in kwargs:
        kwargs['weights_only'] = False
    return _original_torch_load(f, map_location=map_location, pickle_module=pickle_module, **kwargs)

# 替换 torch.load
torch.load = _patched_torch_load


class ImagePredictor:
    def __init__(self, weights_path, img_path, kind, save_path="./runs/result.jpg", conf=0.5):
        """
        初始化ImagePredictor类
        :param weights_path: 权重文件路径
        :param img_path: 输入图像路径
        :param save_path: 结果保存路径
        :param conf: 置信度阈值
        """
        # 检测 GPU 可用性
        self.device = 0 if torch.cuda.is_available() else 'cpu'
        device_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'
        print(f"⚡ 使用设备: {device_name}")
        
        self.model = YOLO(weights_path)
        self.conf = conf
        self.img_path = img_path
        self.save_path = save_path
        # 直接从模型文件动态读取类别名称，无需硬编码
        # 这样添加任何新模型都无需修改此文件
        self.labels = self.model.names  # dict: {0: 'class_name', 1: ...}

    def predict(self):
        """
        预测图像并保存结果
        """
        start_time = time.time()  # 开始计时

        # 执行预测 - 优化配置：使用模型训练时的尺寸以保证准确度
        # 如果模型有训练尺寸记录，则使用它，否则默认 640
        current_imgsz = self.model.overrides.get('imgsz', 640)
        
        results = self.model(
            source=self.img_path,
            conf=self.conf,
            half=False,          # CPU 不支持 FP16
            save_conf=True,
            device=self.device,  # 自动选择设备
            verbose=False,       # 减少输出
            imgsz=current_imgsz,  # 使用优化后的尺寸
            workers=4            # 多线程处理
        )

        end_time = time.time()  # 结束计时
        elapsed_time = end_time - start_time  # 计算用时
        
        print(f"⚡ 预测耗时: {elapsed_time:.3f}秒")

        all_results = {
            'labels': [],  # 存储所有标签
            'confidences': [],  # 存储所有置信度
            'allTime': f"{elapsed_time:.3f}秒"
        }

        try:
            # 检查是否有检测结果
            if len(results) == 0:
                print("未检测到目标，请换一张图片。")
                all_results = {
                    'labels': '预测失败',  # 存储所有标签
                    'confidences': "0.00%",  # 存储所有置信度
                    'allTime': f"{elapsed_time:.3f}秒"
                }
                return all_results

            for result in results:
                # 提取置信度和标签
                confidences = result.boxes.conf if hasattr(result.boxes, 'conf') else []
                labels = result.boxes.cls if hasattr(result.boxes, 'cls') else []

                # 检查 confidences 和 labels 是否为空
                if confidences.numel() == 0 or labels.numel() == 0:
                    print("未检测到目标，请换一张图片。")
                    all_results = {
                        'labels': '预测失败',  # 存储所有标签
                        'confidences': "0.00%",  # 存储所有置信度
                        'allTime': f"{elapsed_time:.3f}秒"
                    }
                    return all_results

                # 获取标签名称和对应置信度
                label_names = [self.labels.get(int(cls), f'Class_{int(cls)}') for cls in labels]
                predictions = list(zip(label_names, confidences))

                # 将每个结果保存到字典中
                for label, conf in predictions:
                    all_results['labels'].append(label)
                    all_results['confidences'].append(f"{conf * 100:.2f}%")

                result.save(filename=self.save_path)  # 保存结果

            return all_results  # 返回包含标签和置信度的字典
        except Exception as e:
            # 如果预测过程中发生异常，打印错误信息并返回空结果
            print(f"预测过程中发生异常: {e}")
            all_results = {
                'labels': '预测失败',  # 存储所有标签
                'confidences': "0.00%",  # 存储所有置信度
                'allTime': f"{elapsed_time:.3f}秒"
            }
            return all_results


if __name__ == '__main__':
    # 初始化预测器
    predictor = ImagePredictor("../weights/mixed_best.pt", "../test.png", 'mixed', save_path="../runs/result.jpg", conf=0.5)

    # 执行预测
    result = predictor.predict()
    labels_str = json.dumps(result['labels'])  # 将列表转换为 JSON 格式的字符串
    confidences_str = json.dumps(result['confidences'])  # 将列表转换为 JSON 格式的字符串
    print(labels_str)
    print(confidences_str)
    print(result['allTime'])