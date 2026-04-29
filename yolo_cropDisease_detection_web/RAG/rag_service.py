import os

class RAGService:
    """
    RAGService (Retrieval-Augmented Generation Service)
    核心职能：
    1. 管理本地作物病害知识库（Markdown 数据集）
    2. 提供基于关键词的本地知识检索与匹配
    3. 为 AI 生成专家报告提供准确的本地上下文参考
    """
    def __init__(self, base_dir=None):
        """
        初始化 RAG 服务
        :param base_dir: (可选) 指向 Flask 项目的 BASE_DIR。
                         由于现在代码就在 RAG 文件夹内，优先使用当前脚本所在目录。
        """
        # 数据目录现在位于当前代码目录下的 dataset 文件夹中
        self.rag_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dataset')
        
        # 兜底处理：如果 dataset 目录不存在或为空，尝试寻找 base_dir 同级的 RAG/dataset
        if not os.path.exists(self.rag_dir) or not any(f.endswith('.md') for f in os.listdir(self.rag_dir)):
            if base_dir:
                temp_dir = os.path.join(os.path.dirname(base_dir), 'RAG', 'dataset')
                if os.path.exists(temp_dir):
                    self.rag_dir = temp_dir

    def list_categories(self):
        """列出知识库中的所有分类文件"""
        if not os.path.exists(self.rag_dir):
            return []
        
        files = []
        for filename in os.listdir(self.rag_dir):
            if filename.endswith('.md'):
                # 移除后缀作为分类名称
                name = filename.replace('.md', '')
                files.append({
                    "id": filename,
                    "name": self._get_friendly_name(name)
                })
        return files

    def get_content(self, filename):
        """获取特定知识库文件的内容"""
        file_path = os.path.join(self.rag_dir, filename)
        if not os.path.exists(file_path) or not filename.endswith('.md'):
            return "文件不存在"
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            return f"读取文件出错: {str(e)}"

    def search(self, query):
        """从知识库中检索相关知识块"""
        if not os.path.exists(self.rag_dir):
            return []
        
        results = []
        # 提取关键词
        keywords = []
        for word in query.replace('、', ' ').replace('，', ' ').replace('。', ' ').split():
            if len(word) > 1:
                keywords.append(word)
        
        if not keywords:
            return []

        for filename in os.listdir(self.rag_dir):
            if filename.endswith('.md'):
                try:
                    with open(os.path.join(self.rag_dir, filename), 'r', encoding='utf-8') as f:
                        content = f.read()
                        # 按二级标题分割
                        sections = content.split('\n## ')
                        for section in sections:
                            match_count = 0
                            for kw in keywords:
                                if kw.lower() in section.lower():
                                    match_count += 1
                            
                            if match_count > 0:
                                # 为段落添加来源标识
                                friendly_name = self._get_friendly_name(filename.replace('.md', ''))
                                text = section.strip()
                                # 如果分割后的部分不带标题前缀，补回来
                                if not text.startswith('## ') and section != sections[0]:
                                    text = '## ' + text
                                
                                results.append({
                                    "source": friendly_name,
                                    "content": text,
                                    "score": match_count
                                })
                except Exception as e:
                    print(f"搜索 RAG 文件 {filename} 出错: {e}")
        
        # 按匹配关键词数量排序
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:10]

    def search_as_text(self, query):
        """返回用于 AI 聊天的拼合文本"""
        results = self.search(query)
        if not results:
            return ""
        
        segments = [f"【来源：{r['source']}】\n{r['content']}" for r in results[:5]]
        return "\n\n---\n\n".join(segments)

    def _get_friendly_name(self, name):
        """将文件名转换为友好的显示名称"""
        mapping = {
            "PlantDoc_Encyclopedia_29": "29类全植物综合百科 (高阶)",
            "Crop_Diseases_Unified_12": "12类作物病害综合百科"
        }
        return mapping.get(name, name)
