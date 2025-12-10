import json
import openai
from openai import OpenAI
import time, threading
import object.utils.utils as utils
import numpy as np

chat=""
Interlocutor=""
record=[] 
LocalLLM=OpenAI(
        base_url="http://192.168.100.200:1234/v1",
        api_key="not-needed"
    )
OPENLLM=OpenAI(
        base_url="https://xiaoai.plus/v1",
        api_key="sk-jh98UHfy1T4PURnJcTsI0Azfrm8R774Fjt4lMOKJNw8O2GCA"
    )
log_file_path = "/home/zyh/MC/1.20.1/logs/latest.log"
functions = ["guide", "search", "dig", "talk"]
def monitor_chat(log_file_path):
    global chat,Interlocutor
    """子线程函数：监听聊天信息"""
    print("Monitoring")
    try:
        with open(log_file_path, "r") as log_file:
            log_file.seek(0, 2) 
            while True:
                line = log_file.readline()
                if "[CHAT]" in line and line_prev != line: 
                    #[20:42:28] [Async Chat Thread - #19/INFO] []: [CHAT] _Fubuki__: test hi
                    Interlocutor = line.strip().split("[CHAT]")[-1].split(": ")[0]
                    print(Interlocutor)
                    chat = line.strip().split(": ")[-1].lower()
                    print(chat)
                    
                else:
                    time.sleep(0.1)
                    line_prev=line  
    except FileNotFoundError:
        print(f"日志文件 {log_file_path} 未找到！请检查路径是否正确。")
    except Exception as e:
        print(f"监听日志文件时发生错误: {e}")

def get_chat():
    global chat
    return chat
def rst_chat():
    global chat
    chat = ""

log_file_path = "/home/zyh/MC/1.20.1/logs/latest.log"

  
def LLM(chat,prompt,bot_name="test"):
    record=[]
    global Interlocutor
    prompt_content = f"Rule: \
                            For all actions, you must provide the parameter <record> to document your actions in one or few sentences, as detailed as you can. \
                            You are a normal dewler in Minecraft, not an assist but a real dewler in the game. \
                            Your name is {bot_name}.\
                            You are communicating with {Interlocutor}, {Interlocutor} is a person.\
                            You always need to call the function named 'operation' and only call once.; \
                            There are mutiple parameters in function 'operation', like action which you should always required to fill it\
                            You need to analyse the input message and execute proper action.\
                            You always need to talk what are you doing or thinking and record it. \
                            Here is the chat content: {chat} and here is the background information: {prompt}, which might can help you to make a decision."
    
    client = OPENLLM
    #step 1: Define 2 functions: self-defined function and text completions
    def operation(action,location=None,item=None,range=10,response="None"): 
        temp = np.array(location)
        if temp.ndim <= 1:
            if action =="guide":
                utils.guide(location)
                return "Guiding..."
            elif action =="search":
                return utils.search(bot_name,item,range)
            elif action =="dig":
                return utils.dig(location)
            elif action == "talk":
                print("talk response=", response)
                return utils.msg(bot_name,str(response))
        else:
            for i,loc in enumerate(location):
                loc= loc[:3]
                print("loc",loc)
                if action =="guide":
                    print("guide,",i)
                    utils.guide(bot_name,loc)
                elif action =="search":
                    print("search,",i)
                    utils.search(bot_name,item,range)
                elif action =="dig":
                    print("dig,",i)
                    utils.dig(bot_name,loc)
                elif action == "talk":
                    print("talk,",i)
                    utils.msg(str(response))
            if action =="guide":
                return "Guiding..."
            elif action =="search":
                return "searching..."
            elif action =="dig":
                return "Digging..."
            elif action == "talk":
                return "talking..."

    def chat_completions(parameter_message):
        
        response = client.chat.completions.create(
            model    = "deepseek-r1-distill-llama-8b" if client is not OPENLLM else "gpt-4o",
            messages = parameter_message,
            tools    = ai_function,
            tool_choice="auto",  # auto is default, but we'll be explicit
        )

        return response.choices[0].message

    #step 2: Define parameters for text completion, and functions for transferring to Tools

    ai_prompt = [{"role"   : "user",
                "content": prompt_content}]

    ai_function = [
        {
            "type"    : "function",
            "function": {
                "name": "operation",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "enum": functions,
                            "description": 
                                "Specify the following parameters without using any special characters: \
                                    <action> (Required): Determines the action you take based on the provided information. \
                                    - For all actions, you must provide the parameter <record> to document your actions. \
                                    - For talking, use action 'talk' and must supply the parameter <response> to state your message. \
                                    - For guiding, use action 'Guide' and must provide the parameter <location> to indicate the destination. Note: 'Guide' here means to designate a target location directly, not to perform navigation or pathfinding.\
                                    - For digging, use action 'Dig' and must provide the parameter <location> to specify the block(s) to dig. Note: <location> may represent a single block (1D) or multiple blocks (2D). 'Dig' also serves as guiding, so invoking it will guide you to the target location and perform the dig. \
                                    - For searching, use action 'Search' and must supply the parameter <item> to indicate what you are looking for. \
                                   ",
                        },
                        
                        "location": {
                            "type": "array",
                            "description": "Location of target block, dimension could be 1 or n. Used only for guide, dig. If you want to get <location> for guiding or digging, you can use <search> action to get them first. e.g. caution:these location are just demos, you can't use them directly  [[-495, 72, 70, 0], [-495, 73, 70, 0], [-495, 71, 71, 0], [-495, 72, 71, 0]] or [-495, 72, 71, 0]",
                            "items": {  # Define items in the array
                                    "type": "array",  # Nested array inside the location array
                                    "items": { 
                                        "type": "number",  # Each item inside the inner array is a number
                                            }
                            }
                            },
                        "item": 
                            {"type": "string", 
                             "description": "This parameter is used only for <search> action,<item> must be english and exists in minecraft. e.g. STONE",
                        },
                        "range": 
                            {"type": "string", 
                             "description": "This parameter is used only for <search> action e.g. 10",
                        },
                        "response": 
                            {"type": "string", 
                             "description": "This is the talking content in a conversation. e.g. 'HI!' ",
                        },   
                        "record": 
                            {"type": "string",
                             "description": 
                             "You always need to record what you are doing or thinking and supply the parameter <record>. This is a MUST parameter. e.g. 'I talked with Jack about the weather.'",
                        },               
                        
                    },
                    "required": ["action","record"],
                },
            },
        }
    ]

    # step 3: first round call text completions, to get the response_message/tool_calls
    first_response = chat_completions(ai_prompt)
    print("first response=",first_response)
    print("\n")
    
    tool_calls = first_response.tool_calls
    print("first tool_calls--->",tool_calls)


    if tool_calls:
            available_functions = {
                "operation": operation,
            }  # only one function in this example, but you can have multiple
            ai_prompt.append(first_response)  # step 4: extend conversation with assistant's reply
            for tool_call in tool_calls:
                    arguments = json.loads(tool_call.function.arguments)
                    
                    rec_temp=arguments.get("record").split(";")
                    for rec in rec_temp:
                        record.append(rec)
                    
                    function_name = tool_call.function.name
                    print("function_name->",function_name)
                    function_to_call = available_functions[function_name]
                    function_args = json.loads(tool_call.function.arguments)
                    function_response = function_to_call(
                        action=function_args.get("action"),
                        location=eval(str((function_args.get("location", [])))),  # 设置默认值为空列表
                        item=function_args.get("item", ""),
                        range=function_args.get("range", 10),
                        response=function_args.get("response", "")
    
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
            tool_calls = second_response.tool_calls
            print("\n second_response --> ", second_response)
            print("\n tool_calls --> ", tool_calls)
            print (Interlocutor)
            ai_prompt = [{
                "role"   : "user",
                "content": prompt_content
            }]
            if tool_calls:
                available_functions = {
                    "operation": operation,
                }  # only one function in this example, but you can have multiple
                ai_prompt.append(second_response)  # step 4: extend conversation with assistant's reply
                print("\nfinal msg2 --> ", ai_prompt)
                for tool_call in tool_calls:
                        function_name = tool_call.function.name
                        
                        function_to_call = available_functions[function_name]
                        function_args = json.loads(tool_call.function.arguments)
                        function_response = function_to_call(
                            action=function_args.get("action"),
                            location=eval(str((function_args.get("location", [])))),  # 设置默认值为空列表
                            item=function_args.get("item", ""),
                            range=function_args.get("range", 10),
                            response=function_args.get("response", "")
                        )
                        ai_prompt.append(
                            {
                                "tool_call_id": tool_call.id,
                                "role": "tool",
                                "name": function_name,
                                "content": function_response,
                            }
                        )
    #print("action record--->", record)
    return record

if __name__ == "__main__":    
    # 创建并启动子线程
    chat = ""
    chat_thread = threading.Thread(target=monitor_chat, args=(log_file_path,), daemon=True)
    chat_thread.start()
    bot_name = "test"
    while True:
        if chat.find(bot_name) != -1:
            chat = chat.replace(bot_name, "").strip()
            
            print("Starting...")
            start_time=time.time()
            LLM(chat)
            end_time=time.time()
            print("time cost",end_time-start_time)
        #else:
            #print("未检测到控制信息！")
        time.sleep(0.1)
    