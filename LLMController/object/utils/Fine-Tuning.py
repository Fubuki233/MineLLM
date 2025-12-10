import json
import time
from openai import OpenAI

# 初始化 OpenAI 客户端
def init_openai_client():
    return OpenAI(
        base_url="http://localhost:11434/v1",  # 替换为你的本地模型地址
        api_key="not-needed"
    )

# 功能列表
FUNCTIONS = [
    "<navigate_action>: Used to navigate the bot to a specific location.",
    "<search_action>: Used to search for a specific item near you. If the location is far away, you need to guide to the goal location first. Returns the block(s)' coordinates.",
    "<dig_action>: Used to guide and dig a specific block.",
    "<talk_action>: Used to talk to the user.",
    "<use_action>: Used to place a block, use an item, eat food, or interact with something (e.g., chest, door, bed, etc.).",
    "<switch_action>: Used to switch to a proper minecraft tool or item, in order to have faster efficiency or use item. "
]

# 任务生成模块
def generate_task(client):
    prompt = f"""
    Rule: You are a task generator for a Minecraft bot. Your job is to create a task that the bot can perform. The task should be clear, actionable, and related to the following functions:
    {FUNCTIONS}
    Your response must strictly follow this format:
    "Task: <task description>"
    Example:
    "Task: Navigate to the village and search for wheat."
    """
    response = client.chat.completions.create(
        model="gemma3:latest",  # 替换为你的模型名称
        messages=[{"role": "system", "content": prompt}]
    )
    task = response.choices[0].message.content.strip()
    return task
# 任务拆解模块
def decompose_task(task, client):
    prompt = f"""
    Rule: You are a skilled action planner. Your job is to decompose the following task into a list of actions using the predefined functions:
    {FUNCTIONS}
    Task: {task}
    Your response must strictly follow the format: ["action1", "action2", ...]
    Example:
    Task: Navigate to the village and harvest wheat.
    Response: ['navigate_action', 'search_action', 'switch_action', 'dig_action', 'talk_action']
    """
    response = client.chat.completions.create(
        model="gemma3:latest",  # 替换为你的模型名称
        messages=[{"role": "system", "content": prompt}]
    )
    try:
        actions = json.loads(response.choices[0].message.content)
        return actions
    except json.JSONDecodeError:
        print("Error decoding response:", response.choices[0].message.content)
        return []

# 保存模块
def save_to_file(data, file_path):
    with open(file_path, "w") as f:
        json.dump(data, f, indent=4)
    print(f"All tasks and actions saved to {file_path}")

# 批量生成模块
def batch_generate(output_file, num_tasks=10, client=None):
    all_data = []  # 用于存储所有任务和拆解结果
    for i in range(num_tasks):
        try:
            task = generate_task(client)
            print(f"Generated task {i+1}: {task}")
            actions = decompose_task(task, client)
            print(f"Decomposed actions for task {i+1}: {actions}")
            all_data.append({"task": task, "actions": actions})
        except Exception as e:
            print(f"Error generating task {i+1}: {e}")
    save_to_file(all_data, output_file)

# 主函数
if __name__ == "__main__":
    output_file = "./all_tasks.json"  # 合并保存到一个文件
    num_of_tasks = 20  # 生成 20 个任务
    openai_client = init_openai_client()
    start_time = time.time()
    batch_generate(output_file, num_of_tasks, client=openai_client)
    end_time = time.time()
    print(f"Generated {num_of_tasks} tasks in {end_time - start_time:.2f} seconds.")