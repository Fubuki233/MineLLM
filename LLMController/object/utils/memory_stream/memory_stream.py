import json
from openai import OpenAI
from mem0 import Memory
#import object.utils.memory_stream.language_analysis as la
#import object.utils.memory_stream.summarize as su
#import object.utils.memory_stream.mem0 as m0
#import memmod
import time, threading, os
import numpy as np
from object.utils.args import memory_path,botname,log_file_path,openai_api_key, openai_base_url, local_model, local_base_url,memorizer_model

memcontent = []
line_prev ="None"
def monitor_chat(log_file_path):
    global chat,line_prev
    print("Memory Monitoring")
    try:
        with open(log_file_path, "r") as log_file:
            log_file.seek(0, 2) 
            while True:
                line = log_file.readline()
                if line_prev != line and line!="":
                    json_data = json.loads(line.strip())
                    memcontent.append([json_data["Time"],json_data["natural_lang"],json_data["id"]])
                    print("New memory content-->",[json_data["Time"],json_data["natural_lang"],json_data["id"]])
                    line_prev=line
                    
                else:
                    time.sleep(0.1)
    except FileNotFoundError:
        print(f"日志文件 {log_file_path} 未找到！请检查路径是否正确。")
    '''except Exception as e:
        print(f"监听日志文件时发生错误: {e}")'''
    
mem_file_path = memory_path


def memory_init(bot_name):

    chat = ""
    log_file_path = f"{mem_file_path}/{bot_name}.txt"
    with open(log_file_path, "r") as log_file:
            lines = log_file.readlines()
            for line in lines:
                try:
                    json_data = json.loads(line.strip())
                    memcontent.append([json_data["Time"],json_data["natural_lang"],json_data["id"]])
                except json.JSONDecodeError:
                    print("非法JSON格式:", line)
                except KeyError:
                    print("Missing 'Time' or 'natural_lang' in JSON:", line.strip())
    os.environ["OPENAI_API_KEY"] = openai_api_key
    os.environ["OPENAI_BASE_URL"] = openai_base_url
    config = {
            "llm": {
                "provider": "openai",
                "config": {
                    "model": memorizer_model,
                    "temperature": 0.2,
                    "max_tokens": 1500,
                }
            }
        }
    '''config = {
    "llm": {
        "provider": "ollama",
        "config": {
            "model": "gemma:latest",
            "temperature": 0,
            "max_tokens": 1024,
        },
    },
}'''
    print("Memory Init")
    m = Memory.from_config(config)
    for content in memcontent:
        buffer = m.add(str(content[1]), bot_name, metadata={"category": str(content[2])})
        print("Adding memory-->",str(content[1]), bot_name, 'metadata={category: ',str(content[2]),'}',buffer)
        print("--------------------")
    #all_memories = m.get_all()
    #print("All init memories-->",all_memories)
    return m

if __name__ == "__main__": 
    m = memory_init()   
    chat_thread = threading.Thread(target=monitor_chat, args=(log_file_path,), daemon=True)
    chat_thread.start()
    print("Related Memories-->",m.search("Where is my home?", "alex"))
    print("--------------------")
    while True:
        time.sleep(0.5)
    