# 项目结构说明

## 📁 核心文件

### Agent 实现
- **first-call.py**: 手动实现的 ReAct Agent
  - 展示 ReAct 范式的完整实现
  - 包含详细的注释和说明
  - 适合学习 Agent 的工作原理

- **langchain_agent.py**: 使用 LangGraph 框架的 Agent
  - 使用框架简化开发
  - 展示生产环境的实现方式
  - 适合学习框架的使用

### 工具和配置
- **tools.py**: 工具函数定义
  - `simple_calculator`: 数学计算工具
  - `real_search`: 实时搜索工具
  - `query_local_knowledge`: RAG 知识库查询工具
  - `deep_think`: 深度推理工具

- **requirements.txt**: 项目依赖列表

### RAG 相关
- **build_rag_hf.py**: RAG 知识库构建脚本
  - 使用 HuggingFace 本地嵌入模型
  - 构建 FAISS 向量索引

- **build_rag_index.py**: RAG 索引构建脚本（简化版）

- **knowledge.txt**: 知识库文档
  - 包含项目相关知识和说明
  - 可以添加自己的知识内容

### 文档
- **README.md**: 项目主文档
  - 快速开始指南
  - 功能说明
  - 学习路径

- **PROJECT_STRUCTURE.md**: 项目结构说明（本文件）

## 🗂️ 目录结构

```
.
├── first-call.py              # 手动实现的 ReAct Agent
├── langchain_agent.py         # LangGraph 框架 Agent
├── tools.py                   # 工具函数定义
├── build_rag_hf.py           # RAG 构建脚本
├── build_rag_index.py        # RAG 索引构建（简化版）
├── knowledge.txt             # 知识库文档
├── requirements.txt          # 项目依赖
├── README.md                 # 项目说明
├── PROJECT_STRUCTURE.md      # 项目结构说明
├── .gitignore               # Git 忽略文件
└── faiss_index/            # RAG 向量索引（自动生成）
    ├── index.faiss
    └── index.pkl
```

## 🎯 学习路径建议

1. **第一步**: 阅读 `README.md` 了解项目概况
2. **第二步**: 运行 `first-call.py` 理解 ReAct 范式
3. **第三步**: 对比 `langchain_agent.py` 学习框架使用
4. **第四步**: 研究 `tools.py` 学习工具定义
5. **第五步**: 运行 `build_rag_hf.py` 学习 RAG
6. **第六步**: 修改和扩展项目

## 🔄 工作流程

### 首次使用
1. 安装依赖: `pip install -r requirements.txt`
2. 配置环境变量: 创建 `.env` 文件
3. 构建 RAG 索引: `python build_rag_hf.py`（可选）
4. 运行 Agent: `python first-call.py`

### 日常使用
- 直接运行 `first-call.py` 或 `langchain_agent.py`
- 需要更新知识库时，编辑 `knowledge.txt` 后重新运行 `build_rag_hf.py`

## 📝 注意事项

- `faiss_index/` 目录会被 `.gitignore` 忽略，需要本地构建
- `.env` 文件包含敏感信息，不要提交到版本控制
- `__pycache__/` 是 Python 缓存，可以删除

