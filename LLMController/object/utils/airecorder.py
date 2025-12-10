import json
import openai
from openai import OpenAI
import time, threading, utils, os
import numpy as np

log_file_path = "/home/zyh/MC/整合包/logs/latest.log"

def monitor_chat(log_file_path):
    global chat,player
    """子线程函数：监听聊天信息"""
    print("Monitoring")
    try:
        with open(log_file_path, "r") as log_file:
            log_file.seek(0, 2) 
            while True:
                line = log_file.readline()
                if line:
                    if "[CHAT]" in line: 
                        chat = line.strip().split(": ")[-1].lower()
                        player = line.strip().split("[CHAT] ")[-1].split(": ")[0]
                        print(chat)
                        print(player)
                else:
                    time.sleep(0.1)  
    except FileNotFoundError:
        print(f"日志文件 {log_file_path} 未找到！请检查路径是否正确。")
    except Exception as e:
        print(f"监听日志文件时发生错误: {e}")

log_file_path = "/home/zyh/MC/整合包/logs/latest.log"

def startrec(player,action,content=""):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    data = {}
    data["Action"] = action
    data["Content"] = content 
    data["Time"] = timestamp
    if not os.path.exists(f"/home/zyh/MC/整合包/logs/playeractions/{player}.log"):
        # 确保目录存在
        os.makedirs(os.path.dirname(log_file_path), exist_ok=True)
        # 创建文件并写入一条初始记录
        with open(log_file_path, "w", encoding="utf-8") as log_file:
            log_file.write("")
    with open(f"/home/zyh/MC/整合包/logs/playeractions/{player}.log", "a") as log_file:
            log_file.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")


         

def LLM():
    print("start LLM")
    client = OpenAI(
        base_url="https://xiaoai.plus/v1",
        api_key="sk-jh98UHfy1T4PURnJcTsI0Azfrm8R774Fjt4lMOKJNw8O2GCA"
    )
    #step 1: Define 2 functions: self-defined function and text completions
    def action(action,response="",goal=None): 
            if action =="start record":
                startrec(player,action,goal)
                return "start record"
            elif action =="stop record":
                 startrec(player,action,goal)
                 return "stop record"
            elif action == "talk":
                print("talk response=", response)
                return utils.msg(str(response),player)
    def chat_completions(parameter_message):
        print(parameter_message)
        response = client.chat.completions.create(
            model    = "gpt-4o",
            messages = parameter_message,
            tools    = ai_function,
            tool_choice="auto",  # auto is default, but we'll be explicit
        )

        return response.choices[0].message

    #step 2: Define parameters for text completion, and functions for transferring to Tools

    ai_prompt = [{"role"   : "user",
                "content": f"Rule: you are a bot in Minecraft; you always need to call the tool; \
                            your language need to be the same as question; you need to analyse the user's require and execute proper action.\
                            Here is the user's require: {chat}"}]

    ai_function = [
        {
            "type"    : "function",
            "function": {
                "name": "action",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "enum": ["start record", "stop record", "talk"],
                            "description": "Action to do accroading to user's require.<start record> means player want to start record their motivation e.g. I want to cut down the trees. After you have reconized a player want to record their actions,use this. <stop record> means player want to stop record their motivation. e.g. Stop record!. After you reconize a player wants to stop recording, use this action, after player stopped recording, you need to talk to the user that you have already received . <talk> is used to talk to the user",
                        },
                        "goal": 
                            {"type": "string", 
                             "description": "This parameter is what the player want to do during recording, only used in <start record> action. e.g. I want to cut down the tree, you will set the goal is <Cut Tree>, <goal> will always in English.",
                        },
                        "response": 
                            {"type": "string", 
                             "description": "talk to the user, you need to use call the tool : \"action\":\"talk\" in order to talk to you owner. e.g. 'HI!' When the last action is start/stop record, you need to use this action to talk to the user that you have already revecied the message.",
                        },
                    },
                    "required": ["action"],
                },
            },
        }
    ]

    # step 3: first round call text completions, to get the response_message/tool_calls
    first_response = chat_completions(ai_prompt)
    print("first response=",first_response)
    print("\n")
    tool_calls = first_response.tool_calls

    if tool_calls:
            available_functions = {
                "action": action,
            }  # only one function in this example, but you can have multiple
            ai_prompt.append(first_response)  # step 4: extend conversation with assistant's reply
            for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_to_call = available_functions[function_name]
                    function_args = json.loads(tool_call.function.arguments)
                    function_response = function_to_call(
                        action=function_args.get("action"),
                        goal=function_args.get("goal"),
                        response=function_args.get("response"),
                    )
                    ai_prompt.append(
                        {
                            "tool_call_id": tool_call.id,
                            "role": "tool",
                            "name": function_name,
                            "content": function_response,
                        }
                    )  # step 5: extend conversation with function response
            print("\nfinal msg1 --> ", ai_prompt)
            second_response = chat_completions(ai_prompt)  # get a new response from the model where it can see the function response
            print("\n second_response --> ", second_response.to_dict())
    tool_calls = second_response.tool_calls
    ai_prompt = [{"role"   : "user",
                "content": f"Rule: you are a bot in Minecraft; you always need to call the tool; \
                            if user ask you the same question, it's not an error, it's normal. \
                            you must give the same anwser if user ask you the same question twice \
                            your language need to be the same as question; you need to analyse the user's require and execute proper action.\
                            Here is the user's require: {chat}"}]
    if tool_calls:
            available_functions = {
                "action": action,
            }  # only one function in this example, but you can have multiple
            ai_prompt.append(second_response)  # step 4: extend conversation with assistant's reply
            for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_to_call = available_functions[function_name]
                    function_args = json.loads(tool_call.function.arguments)
                    function_response = function_to_call(
                        action=function_args.get("action"),
                        goal=function_args.get("goal"),
                        response=function_args.get("response"),
                    )
                    ai_prompt.append(
                        {
                            "tool_call_id": tool_call.id,
                            "role": "tool",
                            "name": function_name,
                            "content": function_response,
                        }
                    )            


if __name__ == "__main__":    
    # 创建并启动子线程
    chat = ""
    player = ""
    chat_thread = threading.Thread(target=monitor_chat, args=(log_file_path,), daemon=True)
    chat_thread.start()
    bot_name = "test"
    while True:
        if chat != "" and player.lower() != bot_name.lower():
            chat = chat.strip()
            print(chat)
            LLM()
            chat = ""
        #else:
            #print("未检测到控制信息！")
        time.sleep(0.1)
    