import os
import sys
import re  # <-- 导入正则表达式库
from tools import simple_calculator, real_search
from openai import OpenAI  # <-- [新] 导入OpenAI库

# 修复 Windows 控制台编码问题
if sys.platform == 'win32':
    try:
        # 尝试设置控制台编码为 UTF-8
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except (AttributeError, ValueError):
        # 如果 reconfigure 不可用，使用环境变量
        os.environ['PYTHONIOENCODING'] = 'utf-8'


tool_registry = {
    "simple_calculator": simple_calculator,
    "real_search": real_search,  # <-- 关键更新
}
# --- [新] Agent的“电话” (API客户端) ---
# 我们使用你第九天成功跑通的配置
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)
# 我们选择你第九天成功跑通的、可靠的“免费主厨”
AGENT_MODEL = "meta-llama/llama-4-scout:free"


# --- Agent的"耳朵" (解析器) ---
def parse_output(llm_output: str) -> dict | None:
    """使用Regex解析LLM的“大脑”输出。"""
    action_pattern = r"Action: (\w+)\((.*?)\)"
    action_match = re.search(action_pattern, llm_output, re.DOTALL)
    final_answer_pattern = r"Final Answer: (.*)"
    final_answer_match = re.search(final_answer_pattern, llm_output, re.DOTALL)

    if action_match:
        tool_name = action_match.group(1)
        tool_params_string = action_match.group(2)  # 这是"city='北京'"
        return {
            "type": "action",
            "tool_name": tool_name,
            "tool_params_string": tool_params_string,
        }
    elif final_answer_match:
        final_answer = final_answer_match.group(1).strip()
        return {"type": "final_answer", "content": final_answer}
    else:
        return None


# --- Agent的“大脑”  ---
SYSTEM_PROMPT = """
你是一个遵循ReAct范式的智能代理。
你的唯一目标是帮助用户找到信息或执行任务。
你必须严格遵循以下的“思考循环”：

1.  **Thought**: 详细分析用户的请求、你之前的步骤、以及最后一次的“观察”（Observation）。
2.  **Action**: 如果你需要更多信息或需要计算，你必须从下面“可用工具”中选择一个来执行。
3.  **Final Answer**: 如果你**已经**获得了足够的信息来回答用户，你必须使用这个格式来回应。

[规则]
- 你必须在`Action`或`Final Answer`中选择一个，且只能选择一个来回应。
- 在你执行`Action`后，你会收到一个`Observation:`（观察）结果。
- [!!! 黄金补丁 !!!] 收到`Observation`后，你的**下一步回复必须**仍然以`Thought:`开头，分析这个`Observation`，然后**要么**决定`Action:`（如果需要更多信息），**要么**决定`Final Answer:`（如果信息足够）。
- [!!! 黄金补丁 !!!] **你绝对不能**在`Observation`后直接回答，你必须使用`Final Answer:`格式。

[可用工具]
- simple_calculator(expression: str): ...
- real_search(query: str): ...

[输出格式约束]
你的输出必须严格遵循以下两种格式之一：

格式 1 (需要工具时):
Thought: [你的思考过程]
Action: [你选择的工具和参数，例如 simple_calculator('10 + 5') 或 real_search('London weather')]

格式 2 (知道答案时):
Thought: [你的思考过程，解释为什么你现在可以回答了]
Final Answer: [你给用户的最终答案]
"""

# --- [!!! 新 !!!] Agent的“记忆” (第12天 黄金标准版) ---
# 注意：我们现在演示了“真实搜索”的完整循环
messages_history = [
    # 1. 我们"黄金标准"的"大脑"
    {"role": "system", "content": SYSTEM_PROMPT},
    # 2. 范例 1: "Final Answer" 路径 (和昨天一样)
    {"role": "user", "content": "你好吗？"},
    {
        "role": "assistant",
        "content": """
Thought: 这是一个简单的社交问候。我不需要使用工具，我可以直接回答。
Final Answer: 我很好，谢谢你的关心。你有什么需要我帮助的吗？
""",
    },
    # 3. 范例 2: "真实搜索" (Action -> Observation -> Final Answer)
    #    这教会了LLM如何“消化”真实的“搜索摘要”
    # 3a. 用户提问
    {"role": "user", "content": "谁是 xAI 的创始人？"},
    # 3b. LLM的第一次回复 (Action)
    {
        "role": "assistant",
        "content": """
Thought: 用户想知道 xAI 的创始人。这是一个我“不知道”的实时事实，我必须使用 real_search 工具。
Action: real_search(query='xAI founder')
""",
    },
    # 3c. [新!] 我们的Python“身体”假装提供了“观察”结果
    #     (这是一个“模拟”的真实搜索结果)
    {
        "role": "user",  # <-- 模拟工具的返回
        "content": "Observation: [1] xAI - Artificial Intelligence: xAI, a new AI company founded by Elon Musk...",
    },
    # 3d. [新!] LLM的第二次回复 (Final Answer)
    #     它“看到”了上面的“搜索摘要”，并进行了“下一步思考”
    {
        "role": "assistant",
        "content": """
Thought: 我已经收到了搜索结果。观察结果[1]明确指出 xAI 是“founded by Elon Musk”。我现在拥有了回答用户问题所需的所有信息。
Final Answer: xAI 的创始人是 Elon Musk。
""",
    },
]


# --- [新] Agent的“中枢神经” (辅助函数) ---
def get_llm_response(current_messages: list) -> str:
    """
    调用LLM“大脑”并获取响应。
    """
    print("--- [Agent]: 正在思考... ---")
    try:
        completion = client.chat.completions.create(
            model=AGENT_MODEL, messages=current_messages
        )
        response_text = completion.choices[0].message.content
        print(f"--- [LLM 回复]:\n{response_text}\n---")
        return response_text
    except Exception as e:
        print(f"\n调用API时出错: {e}")
        return f"Error: {e}"  # 将错误返回，以便循环可以处理它


# --- [新] Agent的“心跳” (主循环) ---
def run_agent_loop(user_query: str):
    """
    运行Agent的主循环。
    这个循环现在可以“闭合”了。
    """

    # 1. 将用户的新问题添加到“记忆”中
    messages_history.append({"role": "user", "content": user_query})

    # 2. 启动“心跳”循环
    #    [新] 我们设置一个最大循环次数，防止“大脑”失控
    max_loops = 5
    loop_count = 0

    while loop_count < max_loops:
        loop_count += 1
        print(f"\n--- [Agent 循环 {loop_count}] ---")

        # 3. “大脑”思考
        llm_output = get_llm_response(current_messages=messages_history)

        # 4. “耳朵”解析
        parsed = parse_output(llm_output)

        if parsed is None:
            # “大脑”输出了“胡言乱语”（不匹配任何格式）
            print(f"--- [Agent 错误]: 无法解析LLM的输出: {llm_output} ---")
            break  # 退出循环

        if parsed["type"] == "final_answer":
            # 5a. “大脑”决定“直接回答”
            print(f"--- [Agent 最终答案]: {parsed['content']} ---")
            break  # 任务完成，退出循环

        if parsed["type"] == "action":
            # 5b. “大脑”决定“使用工具”
            # --- [!!! 关键升级 - 不再 break !!!] ---

            tool_name = parsed["tool_name"]
            tool_params_string = parsed["tool_params_string"]

            print("--- [Agent 决定行动]: ---")
            print(f"    工具: {tool_name}")
            print(f"    参数 (原始): {tool_params_string}")

            # 5c. [新] “参数清理”
            #    这是“身体”的“小脑”，负责将“大脑”的“模糊”指令
            #    转换为“手脚”能“精确”执行的参数
            #    例如: "'10 + 5'" -> "10 + 5"
            #    例如: "query='北京天气'" -> "北京天气"

            tool_params_string = tool_params_string.strip()

            # 检查：它是否是 key=value 格式？
            # (例如: "expression='5 * 10'" 或 "query='天气'")
            if "=" in tool_params_string:
                # 是 key=value 格式。我们只取“=”号 *后面* 的所有内容
                # .split('=', 1) 只分割一次，防止 "10 + 5 = 15" 这样的字符串被破坏
                cleaned_params = tool_params_string.split("=", 1)[-1]
            else:
                # 不是 key=value 格式。
                # (例如，LLM“学乖了”，只输出了 '5 * 10')
                cleaned_params = tool_params_string

            cleaned_params = cleaned_params.strip().strip("'\"").strip()

            # 5d. [新] "身体"执行"手脚"（调用工具）
            if tool_name in tool_registry:
                tool_function = tool_registry[tool_name]

                # [新] 获取"观察"结果
                # 如果工具被 @tool 装饰器包装，使用 .func 获取原始函数
                # 或者使用 .invoke() 方法（需要字典参数）
                if hasattr(tool_function, 'func'):
                    # 使用原始函数
                    observation = tool_function.func(cleaned_params)
                elif hasattr(tool_function, 'invoke'):
                    # 使用 invoke 方法，需要根据工具名称确定参数名
                    param_name = "expression" if tool_name == "simple_calculator" else "query"
                    observation = tool_function.invoke({param_name: cleaned_params})
                else:
                    # 普通函数直接调用
                    observation = tool_function(cleaned_params)
            else:
                observation = (
                    f"Error: 未知的工具 '{tool_name}'。请从[可用工具]列表中选择。"
                )

            # 修复 Unicode 编码问题
            try:
                print(f"--- [Agent 观察]: {observation} ---")
            except UnicodeEncodeError:
                # 如果遇到编码错误，使用安全的编码方式
                observation_safe = observation.encode('utf-8', errors='replace').decode('utf-8')
                print(f"--- [Agent 观察]: {observation_safe} ---")

            # 5e. [!!! 关键循环闭合 !!!]
            #    将“大脑”的“思考”和“工具”的“观察”都添加回“记忆”中
            messages_history.append(
                {"role": "assistant", "content": llm_output}
            )  # Add LLM's own thought/action
            messages_history.append(
                {
                    "role": "user",  # 我们用 "user" 角色来“注入” Observation
                    "content": f"Observation: {observation}",
                }
            )

            # 5f. [新] 继续循环 (Continue)
            #    我们不再 break，循环将自动回到顶部
            #    “大脑”将在下一次“思考”时“看到”这个新的 Observation

    if loop_count >= max_loops:
        print("--- [Agent 错误]: 达到最大循环次数，任务终止。 ---")


# --- 运行Agent ---
if __name__ == "__main__":
    # 获取用户的初始问题
    query = input("你好，Lewis。你有什么问题需要我帮助吗？\n> ")
    run_agent_loop(user_query=query)
