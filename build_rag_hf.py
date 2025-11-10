"""
RAG 知识库构建脚本 - 使用 HuggingFace 本地嵌入模型
这个脚本展示了如何使用免费的本地嵌入模型构建 RAG 知识库

使用方法：
1. 准备知识库文件 knowledge.txt
2. 运行: python build_rag_hf.py
3. 生成的索引会保存在 faiss_index/ 目录
"""
import os
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader

# 设置环境变量（禁用 LangSmith 追踪）
os.environ.setdefault("LANGCHAIN_TRACING_V2", "false")
os.environ.pop("LANGCHAIN_API_KEY", None)
os.environ.pop("LANGSMITH_ENDPOINT", None)

def build_rag_index():
    """构建 RAG 知识库索引"""
    print("--- [RAG 构建] 开始构建知识库索引 ---")
    
    # 1. 检查知识库文件是否存在
    knowledge_file = "knowledge.txt"
    if not os.path.exists(knowledge_file):
        print(f"错误: 找不到知识库文件 {knowledge_file}")
        print("请先创建 knowledge.txt 文件，并添加你的知识内容。")
        return
    
    # 2. 加载知识库文档
    print(f"正在加载知识库文件: {knowledge_file}")
    loader = TextLoader(knowledge_file, encoding='utf-8')
    documents = loader.load()
    
    # 3. 文档分割（将长文档切分成小块）
    print("正在分割文档...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,      # 每个块的最大字符数
        chunk_overlap=50,    # 块之间的重叠字符数
    )
    texts = text_splitter.split_documents(documents)
    print(f"文档已分割为 {len(texts)} 个块")
    
    # 4. 初始化本地嵌入模型（完全免费，无需 API Key）
    print("正在初始化本地嵌入模型...")
    embed_model_name = os.environ.get("EMBED_MODEL", "BAAI/bge-small-zh-v1.5")
    print(f"使用模型: {embed_model_name}")
    
    embeddings = HuggingFaceEmbeddings(
        model_name=embed_model_name,
        model_kwargs={"device": "cpu"},  # 如果有 GPU，可以改成 "cuda"
        encode_kwargs={"normalize_embeddings": True},  # 归一化便于余弦相似度计算
    )
    
    # 5. 构建 FAISS 向量索引
    print("正在构建向量索引（这可能需要几分钟）...")
    db = FAISS.from_documents(texts, embeddings)
    
    # 6. 保存索引
    index_dir = "faiss_index"
    print(f"正在保存索引到: {index_dir}/")
    db.save_local(index_dir)
    
    print("--- [RAG 构建] 完成！索引已保存 ---")
    print(f"你现在可以使用 tools.py 中的 query_local_knowledge 工具来查询知识库了。")

if __name__ == "__main__":
    build_rag_index()

