"""
LangGraph Agent 实现示例
使用 LangGraph 框架构建的 ReAct Agent，展示了更高级的 Agent 实现方式。

与 first-call.py 的区别：
- first-call.py: 手动实现 ReAct 循环，更底层，便于理解原理
- langchain_agent.py: 使用 LangGraph 框架，更简洁，适合生产环境
"""
import os
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.tools import tool
from dotenv import load_dotenv

load_dotenv()

os.environ.setdefault("LANGCHAIN_TRACING_V2", "false")
os.environ.pop("LANGCHAIN_API_KEY", None)
os.environ.pop("LANGSMITH_ENDPOINT", None)

# --- 工具定义 ---
@tool
def simple_calculator(expression: str) -> str:
    """计算数学表达式"""
    try:
        return str(eval(expression))
    except Exception:
        return "计算错误"

@tool
def real_search(query: str) -> str:
    """搜索实时信息"""
    return f"[搜索结果] {query}（模拟）"

@tool
def query_local_knowledge(query: str) -> str:
    """查询 Lewis 项目知识"""
    return f"[本地知识] {query} 的相关信息（模拟）"

@tool
def deep_think(problem: str) -> str:
    """深度思考复杂问题"""
    return f"[深度思考] {problem} 的解决方案：分步拆解 + 优先级排序"

tools = [simple_calculator, real_search, query_local_knowledge, deep_think]

# --- LLM 配置 ---
llm = ChatOpenAI(
    model="meta-llama/llama-4-maverick:free",
    openai_api_key=os.environ.get("OPENROUTER_API_KEY"),
    openai_api_base=os.environ.get("OPENROUTER_API_BASE"),
)

# --- Agent 创建 ---
agent = create_react_agent(llm, tools)

# --- 主循环 ---
if __name__ == "__main__":
    print("\n--- [LangGraph Agent 已启动] ---")
    print(f" 已加载\"大脑\": {llm.model_name}")
    print(f" 已加载\"手脚\": {[t.name for t in tools]}")
    print("\n输入 'exit' 退出程序。")
    print("=" * 50)

    messages = []

    while True:
        try:
            user_input = input("\n[Lewis]: ")
            if user_input.lower() == "exit":
                print("\n--- [Agent 已关闭] ---")
                break

            messages.append(HumanMessage(content=user_input))

            print("\n[Agent 思考中...]")
            for chunk in agent.stream({"messages": messages}, stream_mode="values"):
                last = chunk["messages"][-1]
                if isinstance(last, AIMessage) and last.content:
                    print(last.content, end="", flush=True)
            print()

            messages.append(AIMessage(content=last.content))

            if len(messages) > 20:
                messages = messages[-20:]

        except KeyboardInterrupt:
            print("\n\n--- [强制退出] ---")
            break
        except Exception as e:
            print(f"\n[错误]: {e}")

