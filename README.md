# 🌸 星舰物流智能客服 Agent 中台 (Starship Logistics Agent)

本项目是一款基于 **LangGraph** 状态机编排框架与 **DeepSeek** 大模型驱动的智能售后客服系统。系统集成了 **RAG (检索增强生成)**、**多工单自动化校验**以及核心的**人机协同审批流**。

## 🚀 核心亮点

- **双屏监控中台**：基于 Gradio 构建的 UI 界面，左屏提供实时客服对话窗口，右屏同步展示后台 Agent 执行逻辑与状态日志，实现过程透明化。
- **LangGraph 状态机编排**：弃用传统的线性链式逻辑，采用有向无环图 (DAG) 管理对话状态，支持复杂的逻辑回环与工具调用。
- **安全审批拦截 (Human-in-the-loop)**：针对敏感的“理赔/退款”操作，系统会自动拦截并挂起任务至待审批队列，需人类主管审核后方可落库，彻底规避 AI 资损风险。
- **本地 RAG 知识库**：集成 FAISS 向量数据库与 sentence-transformers 模型，实现企业售后政策 (company_rules.txt) 的精准语义检索。

## 🛠️ 技术栈

- **核心框架**: LangGraph, LangChain
- **大语言模型**: DeepSeek-V3
- **界面开发**: Gradio
- **向量数据库**: FAISS
- **环境管理**: Python Dotenv, HuggingFace (Embeddings)

## 📦 快速启动

1. **配置环境**:
   在根目录下创建 `.env` 文件并填入 API Key：
   ```text
   DEEPSEEK_API_KEY=your_key_here
