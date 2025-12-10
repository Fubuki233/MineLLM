
import json
import openai
from openai import OpenAI
import time, threading ,os
import numpy as np
import object.utils.memory_stream.language_analysis as la
from collections import defaultdict

lastsumarizetime= -1
grouped_data = defaultdict(list)
LocalLLM=OpenAI(
        base_url="http://192.168.100.200:1234/v1",
        api_key="not-needed"
    )
OPENLLM=OpenAI(
        base_url="https://xiaoai.plus/v1",
        api_key="sk-jh98UHfy1T4PURnJcTsI0Azfrm8R774Fjt4lMOKJNw8O2GCA"
    )
client = OPENLLM
def sum(file_path,bot_name,target_time,prompt):
    natural_lang = [] 
    client = OPENLLM
    #step 1: Define 2 functions: self-defined function and text completions
    try:
        print("file_path--->",f"{file_path}/{bot_name}.txt", "r")
        with open(f"{file_path}/{bot_name}.txt", "r") as log_file:
            lines = log_file.readlines()
            #print("lines--->",lines)
            temp = lines.copy()
            print(len(lines),lines)
            for line in lines:
                    print("line--->",line)
                    try:
                        json_data = json.loads(line.strip())
                        print("json_data[Time]--->",json_data["Time"])
                        print("target_time--->",target_time)
                        if float(json_data["Time"]) >= target_time:
                            natural_lang.append(str(json_data["natural_lang"]))
                    except json.JSONDecodeError:
                        print("Invalid JSON format:", line)
                        return
                    except KeyError:
                        print("Missing 'Time' or 'natural_lang' in JSON:", line.strip())
                        return
        print("natural_lang--->",natural_lang)
    except FileNotFoundError:
        print(f"File not found: {f"{file_path}/{bot_name}.txt"}")
        return
    except Exception as e:
        print(f"An error occurred: {e}")
    def Save_summary(summary): 
        print("summary-->",summary)
        #la.MS(file_path,bot_name,summary)
    def chat_completions(parameter_message):
        
        response = client.chat.completions.create(
            model    = "gpt-4o",
            messages = parameter_message,
            tools    = ai_function,
            tool_choice="auto",  # auto is default, but we'll be explicit
        )

        return response.choices[0].message

    #step 2: Define parameters for text completion, and functions for transferring to Tools

    ai_prompt = [{"role"   : "user",
                "content": 
                        f"AI, you are a highly skilled linguistic analyzer. Your task is to:\n"
                        f"1. Find the sentences which have connections with the promopt I give you\n"
                        f"2. Infer any deeper implications or relationships (e.g., romantic or causal connections) based on these sentences.\n"
                        f"3. Summary these sentences \n"
                        f"Example:\n"
                        f"Input: 'Today, I have a date with Mary. We went to watch a movie after two weeks.'\n"
                        f"Output: 'I might be starting a romantic relationship with Mary as my partner.'\n"
                        f"Here is the prompt: {prompt} and here are the sentences: {natural_lang}"}]

    ai_function = [
        {
            "type"    : "function",
            "function": {
                "name": "Save_summary",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "summary": {
                            "type": "string",
                            "description": "The input summary sentence in natural language. Translate non-English inputs to English.",
                        }
                    },
                    "required": ["summary"],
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
                "Save_summary": Save_summary,
            }  # only one function in this example, but you can have multiple
            ai_prompt.append(first_response)  # step 4: extend conversation with assistant's reply
            for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    
                    function_to_call = available_functions[function_name]
                    function_args = json.loads(tool_call.function.arguments)
                    function_response = function_to_call(
                        summary=function_args.get("summary"),

                    )
                    ai_prompt.append(
                        {
                            "tool_call_id": tool_call.id,
                            "role": "tool",
                            "name": function_name,
                            "content": function_response,
                        }
                    )  # step 5: extend conversation with function response
            #print("\nfinal msg1 --> ", ai_prompt)
            '''second_response = chat_completions(ai_prompt)  # get a new response from the model where it can see the function response
            print("\n second_response --> ", second_response)'''
            summary=function_args.get("summary")
            return summary