    import os
import zipfile
import shutil
from datetime import datetime

# 配置
PROJECT_NAME = "YOLO_CropDisease_System"
OUTPUT_ZIP = f"{PROJECT_NAME}_Submission.zip"

# 需要排除的目录和文件
EXCLUDE_DIRS = {
    'node_modules', '__pycache__', '.git', '.idea', '.vscode', 
    'runs', 'dataset', 'target', 'files', 'logs', 'dist', 'coverage'
}
EXCLUDE_FILES = {
    '.DS_Store', 'Thumbs.db', OUTPUT_ZIP, 'package.py', 'zip_project.py',
    'package-lock.json', 'yarn.lock'  # 可选：如果只需要 package.json
}
EXCLUDE_EXTENSIONS = {'.log', '.tmp', '.bak'}

def is_excluded(path, name):
    # 检查扩展名
    if any(name.endswith(ext) for ext in EXCLUDE_EXTENSIONS):
        return True
    # 检查文件名
    if name in EXCLUDE_FILES:
        return True
    # 检查目录（如果是目录）
    if name in EXCLUDE_DIRS:
        return True
    return False

def zip_project():
    start_time = datetime.now()
    print(f"[{start_time.strftime('%H:%M:%S')}] 开始打包项目...")
    
    # 获取脚本所在目录作为根目录
    root_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 如果存在旧的 zip，先删除
    zip_path = os.path.join(root_dir, OUTPUT_ZIP)
    if os.path.exists(zip_path):
        os.remove(zip_path)
        print(f"已删除旧文件: {OUTPUT_ZIP}")

    file_count = 0
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zipf:
        for root, dirs, files in os.walk(root_dir):
            # 修改 dirs 列表以跳过排除的目录（必须原地修改）
            dirs[:] = [d for d in dirs if not is_excluded(root, d)]
            
            for file in files:
                if is_excluded(root, file):
                    continue
                
                # 检查文件路径中是否包含排除的目录（用于处理嵌套情况）
                rel_path = os.path.relpath(os.path.join(root, file), root_dir)
                if any(d in rel_path.split(os.sep) for d in EXCLUDE_DIRS):
                    continue

                abs_path = os.path.join(root, file)
                zipf.write(abs_path, rel_path)
                file_count += 1
                # print(f"添加: {rel_path}")

    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    size_mb = os.path.getsize(zip_path) / (1024 * 1024)
    
    print(f"\n✅ 打包完成！")
    print(f"📄 文件名: {OUTPUT_ZIP}")
    print(f"💾 大小: {size_mb:.2f} MB")
    print(f"📂 包含文件数: {file_count}")
    print(f"⏱️ 耗时: {duration:.2f} 秒")

if __name__ == '__main__':
    zip_project()
