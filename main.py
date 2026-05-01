import uuid
import warnings
import gradio as gr

warnings.filterwarnings("ignore")
print("⏳ 正在唤醒系统并加载知识库，请稍候...")

# 从 agent 模块导入已实例化的对象
from agent import agent_with_chat_history

session_id = str(uuid.uuid4())
config = {"configurable": {"session_id": session_id}}


def chat_with_agent(user_message, history):
    if history is None:
        history = []
    try:
        # 调用 Agent 获取回复
        response = agent_with_chat_history.invoke({"input": user_message}, config)

        # 🚀 绝杀方案：使用新版强制要求的字典格式，不再使用元组
        history.append({"role": "user", "content": user_message})
        history.append({"role": "assistant", "content": response['output']})

        log_msg = f"✅ 状态：已回复\n用户意图: {user_message[:20]}...\nSessionID: {session_id}"
        return "", history, log_msg
    except Exception as e:
        history.append({"role": "user", "content": user_message})
        history.append({"role": "assistant", "content": f"⚠️ 系统繁忙: {str(e)}"})
        return "", history, "发生错误"


# === 网页 UI 布局 ===
with gr.Blocks(title="星际物流中台") as demo:
    gr.Markdown("# 🌸 星际物流智能客服双屏监控台")
    with gr.Row():
        with gr.Column(scale=2):
            # 🚀 绝杀方案：去掉所有引起版本冲突的主题和 type 参数，化繁为简
            chatbot = gr.Chatbot(height=500, label="用户对话窗")
            msg = gr.Textbox(label="在此输入消息并按回车", placeholder="你好，我的单号是 ORD-123456")
            gr.ClearButton([msg, chatbot])
        with gr.Column(scale=1):
            log_box = gr.Textbox(label="后台执行日志", lines=20, interactive=False)

    msg.submit(chat_with_agent, [msg, chatbot], [msg, chatbot, log_box])

if __name__ == "__main__":
    print("🚀 网页端启动成功，请在浏览器查看。")
    demo.launch(inbrowser=True)