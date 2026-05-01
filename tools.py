import os
import requests
from langchain_core.tools import tool
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from database import read_db, DB_ORDERS_FILE, add_pending_ticket


@tool
def get_real_weather_skill(city_name: str) -> str:
    """查询实时天气的工具。"""
    try:
        response = requests.get(f"https://wttr.in/{city_name}?format=3", timeout=5)
        return response.text if response.status_code == 200 else "天气接口暂不可用。"
    except Exception as e:
        return f"网络请求失败：{str(e)}"


@tool
def check_order_skill(order_id: str) -> str:
    """验证订单号是否真实存在。注意：必须是 ORD- 开头！"""
    orders_db = read_db(DB_ORDERS_FILE)
    if order_id in orders_db:
        info = orders_db[order_id]
        return f"订单有效。商品：{info['item']}，状态：{info['status']}，收件人：{info['buyer']}。"
    else:
        return "【警告】查无此订单，这是一个无效订单号！"


@tool
def submit_support_ticket(order_id: str, issue_description: str) -> str:
    """提交售后工单。此操作会发送给人类主管审核，不会直接生效。"""
    ticket_id = add_pending_ticket(order_id, issue_description)
    return f"【系统拦截】理赔申请已提交！挂起单号：{ticket_id}。请告知顾客：'申请已提交，请耐心等待审批'。"


def setup_rag_tool():
    """初始化 RAG 知识库工具"""
    rule_file = "company_rules.txt"
    if not os.path.exists(rule_file):
        with open(rule_file, "w", encoding="utf-8") as f:
            f.write("星际物流政策：所有生鲜类商品不支持退换。非生鲜类商品在签收7天内可申请赔付。")

    try:
        loader = TextLoader(rule_file, encoding="utf-8")
        docs = loader.load()
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=100, chunk_overlap=20)
        splits = text_splitter.split_documents(docs)
        embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        vectorstore = FAISS.from_documents(splits, embeddings)
        retriever = vectorstore.as_retriever()

        @tool
        def company_policy_rag(query: str) -> str:
            """查询公司的退换货、赔偿政策规则。"""
            found_docs = retriever.invoke(query)
            return "\n\n".join([doc.page_content for doc in found_docs])

        return company_policy_rag
    except Exception as e:
        return None


def get_all_tools():
    tools = [get_real_weather_skill, check_order_skill, submit_support_ticket]
    rag_tool = setup_rag_tool()
    if rag_tool:
        tools.append(rag_tool)
    return tools