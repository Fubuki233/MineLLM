import ast
import json
import re
import openai
from openai import OpenAI
import time, threading
import object.utils.utils as utils
from object.utils.utils import  extract_think_and_output
import object.utils.ai_functions as ai_functions
import object.utils.continous_action_module as continous_action_module
import object.utils.memory_stream.memory_stream as mem
import numpy as np
from langdetect import detect
from object.utils.continous_action_module import instructions
from object.utils.guidence import guidence
import base64
from object.utils.args import openai_api_key,openai_base_url,analyst_model,local_base_url,local_model,plan_model,memorizer_model,operator_model,log_file_path

chat=""
Interlocutor=""
current_mem = ""
record=[] 

#--------------------智能体工具--------------------------
operator_function = ai_functions.operator_function
memorizer_function = ai_functions.memorizer_function
continuous_action = continous_action_module.continous_action
#-------------------------------------------------------


class TaskAnalyzer:
    def __init__(self,helper):
        self.llm_client = OpenAI(
            base_url=openai_base_url,
            api_key=openai_api_key
        )
        self.previous_responses = []
        self.previous_actions = []
        self.helper = helper
    
    def analyze(self, new_response,actions):
            """
            Analyze the current response and executed actions to determine 
            whether to continue executing new actions and provide guidance
            for the next best step.
            
            Returns:
            {   
                
                "continue": True/False,
                "reason": "Reason for decision",
                "next_step": "Next step guidance"
            }
            """
            # Check if the new response is a repeat of previous responses
            '''if new_response in self.previous_responses:
                return {
                    "continue": False,
                    "reason": "Detected duplicate response, avoiding loop",
                    "next_step": "Terminate current task"
                }'''
            self.previous_actions = actions
            print("previous_actions--->", self.previous_actions)
            
            # Save response history (keeping max 3)
            self.previous_responses.append(new_response)
            if len(self.previous_responses) > 3:
                self.previous_responses.pop(0)

            print("previous_responses len--->", len(self.previous_responses))
            
            
            # Analyze all executed actions
            prompt = [{
                    "role": "system",
                    "content": "You are an intelligent task analyzer. Do NOT summarize or omit ANY information. Keep ALL original data intact. Your role is to preserve ALL details while analyzing Minecraft actions."
                }, {
                    "role": "user",
                    "content": f"""
            IMPORTANT: DO NOT SUMMARIZE OR OMIT ANY DATA. PRESERVE ALL ORIGINAL INFORMATION. WHEN DATA HAS BEEN UPDATED YOU NEED TO DELETE THE OLDER ONE(e.g. WHEN TWO SERIES OF DATA CONTAINS <Action search WHEAT_SEEDS finished> BOTH, YOU SHOULD ONLY KEEP THE NEWER ONE).
            Determine:
            1. The SPECIFIC task(s) requested by the user
            2. The boundaries of what should and should NOT be done
            3. Any constraints or limitations mentioned
            4. Any action should refer to the related knowledge base and user instructions

            Knowledge base: {self.helper}

            Response history (MUST BE PRESERVED COMPLETELY): {new_response}
            previous actions (MUST BE PRESERVED COMPLETELY): {self.previous_actions}

            Please analyze the following action sequence and determine:
            1. Whether the main objectives of the task have been completed
            2. Whether more actions need to be executed
            3. PRESERVE ALL INFORMATION from the response history EXACTLY AS IS
            4. What should be done next if continuation is needed based on the knowledge base

            Please respond in JSON format:
            {{
            "continue": true/false,
            "information": "COMPLETE_ORIGINAL_DATA_HERE",
            "action": "LAST_ACTION_EXECUTED",
            "next_step": "NEXT_ACTION_TO_EXECUTE"
            "current stage": "CURRENT_STAGE_OF_EXECUTION",
            "rest stage": "REMAINING_STEPS_TO_EXECUTE",
            }}
                    """
                }]
            
            print("Task Analyzing...")
            sr_time = time.time()
            response = self.llm_client.chat.completions.create(
                    model = analyst_model,
                    messages=prompt,
                    response_format={"type": "json_object"}
                )
            print("Task Analysis Response:", (response.choices[0].message.content))
            result = json.loads((response.choices[0].message.content))
            ed_time = time.time()
            print("Task Analysis Time:", ed_time - sr_time)
            return result

def monitor_chat(log_file_path):
    global chat,Interlocutor
    """子线程函数：监听聊天信息"""
    print("Initializing")
    try:
        with open(log_file_path, "r") as log_file:
            log_file.seek(0, 2) 
            while True:
                line = log_file.readline()
                if "INFO" in line and line_prev != line: 
                    #[17:18:44 INFO]: <123> >
                    if "<" in line and ">" in line:
                        Interlocutor = line.split("<")[1].split(">")[0]  
                        chat = line.split("> ")[1].strip() 
                        print(f"Interlocutor: {Interlocutor}, Chat: {chat}")
                    
                else:
                    time.sleep(0.1)
                    line_prev=line  
    except FileNotFoundError:
        print(f"日志文件 {log_file_path} 未找到")
    except Exception as e:
        print(f"监听日志文件时发生错误: {e}")

def get_chat():
    global chat
    return chat,Interlocutor
def rst_chat():
    global chat
    chat = ""




def is_english(text):
    try:
        return detect(text) == "en"
    except:
        return True



def LLM(mem,chat,bot_name="alex",Interlocutor=""):
    
    
    global current_mem
    LocalLLM=OpenAI(
        base_url=local_base_url,
        api_key="not-needed"
    )
    OPENLLM=OpenAI(
        base_url = openai_base_url,
        api_key = openai_api_key
    )


    client_plan = LocalLLM
    client_memorizer = LocalLLM
    client_operator = OPENLLM
    localModel = local_model
    def plan_completions(parameter_message):
        
        response = client_plan.chat.completions.create(
            model    = local_model if client_plan is not OPENLLM else plan_model,
            messages = parameter_message,
        )

        return extract_think_and_output(response.choices[0].message.content)

    def memorizer_completions(parameter_message):
        
        response = client_memorizer.chat.completions.create(
            model    = localModel if client_memorizer is not OPENLLM else memorizer_model,
            messages = parameter_message,
            tools    = memorizer_function,
            tool_choice="auto", 
        )

        return (response.choices[0].message)

    def operator_completions(parameter_message):
        
        response = client_operator.chat.completions.create(
            model    = localModel if client_operator is not OPENLLM else operator_model,
            messages = parameter_message,
            tools    = operator_function,
            tool_choice="auto",  
        )

        return (response.choices[0].message)
    
    def memory_recall(question, mem=mem):
        print("memory_recall")
        global current_mem
        print("question--->", question)
        results = mem.search(question, bot_name)
        if results and results['results']:
            top_five_memories = sorted(results['results'], key=lambda x: x['score'], reverse=True)[:5]
            current_mem = "\n".join([memory['memory'] for memory in top_five_memories])
            print("Top 5 memories:", current_mem)
            return current_mem
        print("no related memories")
        current_mem = "None"
        return None
    
    def navigate_action(location):
        if isinstance(location[0], list):  
            for loc in location:
                utils.guide(bot_name,loc)  
                print(f"Navigating to location: {loc}")
            return f"Action navigate finished, successfully reached all goal locations: {location}"
        else:
            utils.guide(bot_name,location)  
            return f"Action navigate finished, successfully reached the goal location: {location}"
        
    def search_action(item, range=10,arg=None,para=None):
        if isinstance(item, list):
            blockList = []
            for it in item:
                blocks = utils.search(bot_name,it, range, arg, para) 
                blockList.extend(blocks)  
                print(f"Searching for item: {item}, {item} blocks are: {blockList}")
            return f"Action search {item} finished, {item} blocks are: {blockList}"
        else:
            blockList = utils.search(bot_name,item, range, arg, para)  
            print(f"Searching for item: {item}, {item} blocks are: {blockList}")
            return f"Action search {item} finished, {item} blocks are: {blockList}"

        
    def search_action_(item, range=10,arg=None,para=None):
        if isinstance(item, list):
            blockList = []
            for it in item:
                blocks = utils.search(bot_name,it,range, arg, para) 
                blockList.extend(blocks)  
                print(f"Searching for item: {item}, {item} blocks are: {blockList}")
            return blockList
        else:
            blockList = utils.search(bot_name,item, range, arg, para)  
            print(f"Searching for item: {item}, {item} blocks are: {blockList}")
            return blockList
    
    def see_action(range=10):
            blockList = utils.see(bot_name, range)  
            print(f"Seeing: {blockList}")
            return f"Action see finished, I can see {blockList}"

    def dig_action(location):
        if isinstance(location[0], list): 
            item = utils.whatisthis(location[0])[0][0] 
            for loc in location:
                utils.dig(bot_name,loc) 
                time.sleep(0.5)
                print(f"Digging at location: {loc}")
            return f"Action dig {item} finished, successfully dug all {item} at loactions: {location} total number: {len(location)}"
        else:
            item = utils.whatisthis(location) 
            utils.dig(bot_name,location) 
            print(f"Digging at location: {location}")
            return f"Action dig {item} finished, successfully dug all {item} at loaction: {location} total number: 1"
        
    def talk_action(response, isterminate=False):
        print("talk response=", response)
        utils.msg(bot_name, str(response))
        if isterminate:
            print("terminate")
            return f"Action talk finished, terminate, content is: {response}"
        return f"Action talk finished, content is: {response}"
    
    def use_action():
        data = json.loads(utils.status(bot_name))["player inventory"]
        item_name = next((item['itemName'] for item in data if item['slot'] == 0), None)
        utils.use(bot_name)
        print(f"using")
        return f"Action use {item_name} finished"
        
    def interact_block_action(location):
        location = eval(location)
        if isinstance(location[0], list):  
            blocks = []
            for loc in location:
                blocks.append(utils.interact(loc,bot_name))
                print(f"using at location: {location}")
                time.sleep(0.5)
            return f"Action interact_block finished,  target info:{blocks}"
        else:
            block = utils.interact(location,bot_name)
            print(f"using at location: {location}")
            time.sleep(0.5)
            return f"Action interact_block finished,  target info:{block}"

    def search_and_interact_block_action(block,range=10,arg=None,para=None):
        try:
            location = search_action_(block, range, arg, para)
        except Exception as e:
            return f"Action use unfinished, block: {block} not found,"
        if isinstance(location[0], list):  
            for loc in location:
                utils.interact(loc,bot_name)
                time.sleep(0.5)
            print(f"using at location: {location}, block: {block}")
            return f"Action use finished, target location: {location}, block: {block}"
        else:
            if isinstance(location, list): 
                utils.interact(location,bot_name)
                
                print(f"using at location: {location}, block: {block}")
                time.sleep(0.5)
                return f"Action use finished, target location: {location}, block: {block}"
            else:
                return f"Action use unfinished, block: {block}"

    def switch_action(slot):
        utils.switch(bot_name,slot)
        print(f"switching : {slot}")
        data = json.loads(utils.status(bot_name))["player inventory"]
        item_name = next((item['itemName'] for item in data if item['slot'] == 0), None)
        return f"action switch finished : {slot}, item:{item_name}"
    
    def getinventoryinfo_action(item_id=None):
        print("getinventoryinfo_action",item_id)
        inventory = json.loads(utils.status(bot_name))["player inventory"]
        if not inventory:
            return "Inventory is empty."
        if item_id is None:
            return "Item not found in inventory."
        else:
            # 搜索指定物品
            item_id = str(item_id).upper()
            matches = [item for item in inventory if item.get("itemName", "").upper() == item_id]
            if not matches:
                return f"Item {item_id} not found in inventory."
            result = []
            for item in matches:
                count = item.get("itemCount", item.get("count", 1))
                slot = item.get("slot", -1)
                result.append(f"{item_id} x{count} ,slot {slot}")
            return f"Inventory info: {result}"
    
    def chest2inv_action(location, chest_slot, player_slot):
        return utils.chest2inv(bot_name, int(location[0]), int(location[1]), int(location[2]), int(chest_slot), int(player_slot))

    def inv2chest_action(location, player_slot, chest_slot):
        return utils.inv2chest(bot_name, int(location[0]), int(location[1]), int(location[2]), int(player_slot), int(chest_slot))

    def furnace2inv_action(furnace_location, furnace_slot, player_slot):
        return utils.furnace2inv(bot_name, int(furnace_location[0]), int(furnace_location[1]), int(furnace_location[2]), furnace_slot, int(player_slot))

    def inv2furnace_action(furnace_location, player_slot, furnace_slot):
        return utils.inv2furnace(bot_name, int(furnace_location[0]), int(furnace_location[1]), int(furnace_location[2]), int(player_slot), furnace_slot)
    def getchestinfo_action(location):
        return utils.getchestinfo(bot_name, int(location[0]), int(location[1]), int(location[2]))

    def getfurnaceinfo_action(furnace_location):
        return utils.getfurnaceinfo(bot_name, int(furnace_location[0]), int(furnace_location[1]), int(furnace_location[2]))
    def end_action():
        print("end action")
        return f"Action end finished"
    
    def drop_action():
        data = json.loads(utils.status(bot_name))["player inventory"]
        item_name = next((item['itemName'] for item in data if item['slot'] == 0), None)
        utils.drop(bot_name)
        print(f"drop")
        
        return f"Action drop {item_name} finished"

    prev_function_name = ""
    def continuous_implement(ai_prompt):
        second_response = operator_completions(ai_prompt)  # get a new response from the model where it can see the function response
        tool_calls = second_response.tool_calls
        print("\n tool_calls --> ", tool_calls)
        action_response1 = []
        if tool_calls:
                available_functions = {
                    "navigate_action": navigate_action,
                    "search_action": search_action,
                    "dig_action": dig_action,
                    "talk_action": talk_action,
                    "use_action": use_action,
                    "switch_action": switch_action,
                    "see_action": see_action,
                    "interact_block_action": interact_block_action,
                    "search_and_interact_block_action": search_and_interact_block_action,
                    "chest2inv_action": chest2inv_action,
                    "inv2chest_action": inv2chest_action,
                    "furnace2inv_action": furnace2inv_action,
                    "inv2furnace_action": inv2furnace_action,
                    "getchestinfo_action": getchestinfo_action,
                    "getfurnaceinfo_action": getfurnaceinfo_action,
                    "end_action": end_action,
                    "getinventoryinfo_action": getinventoryinfo_action,
                    "drop_action": drop_action,
                }
                
                
                for tool_call in tool_calls:
                            function_name = tool_call.function.name
                            print("function_name->", function_name)
                            function_to_call = available_functions[function_name]
                            function_args = json.loads(tool_call.function.arguments)
                            print("function_args--->", tool_call.function.arguments)
                            action_response1.append((function_to_call(**function_args)))
                            print("action_response1--->", action_response1)
                            
                            if(function_name=="end_action" ):
                                print("end action")
                                return str(action_response1)
                            if((function_name == "talk_action" and function_args.get("terminate") == True)):
                                return str(action_response1)
                        
                return str(action_response1),function_name
                        
        else:
            return None

    
    def record_action(chat,current_mem,record,bot_name,Interlocutor):
        prompt_planner = f"Rule: \
                                You are a skilled summarizer named {bot_name}, and you are talking to <{Interlocutor}> (if it's None or system, it's a system command). Your task is to summarize what happened based on the given chat content, action record, and memory. \
                                Here is the chat content: {chat}, Here is the action record: {record}, and here is the memory content: {current_mem}. \
                                Your response should include: \
                                1. A concise summary of what happened, it should as detailed as in one sentence . e.g., 'Me and Jack are good friends , I need to remember, I turned the light at living room.' \
                                2. Indicate whether this event influences you the most or also influences the other (e.g., 'self' for {bot_name} or {Interlocutor}). \
                                3. Your response must strictly follow the list format(no additional chatacters): e.g.: [\'event summary\', \'self\']\
                                4. If you will learn a new knowledge, the output format is [\' My home located at: x=300 y=0 z=100.\', \'knowledge\']. "
        ai_prompt = [{
            "role": "user",
            "content": prompt_planner
        }]
        result = plan_completions(ai_prompt)
        try: result = ast.literal_eval(result)
        except Exception as e:
            print(f"Error in evaluating the plan_completions output: {e}")
            print("plan_completions output:", result)
            result = ""
        print("result--->", result)
        return result

    first_start_time = time.time()
    prompt_content0 = f"""
        Rule: You are a Minecraft bot named <{bot_name}>. 
        You are communicating with <{Interlocutor}>(if it's None or system, it's a system command). 
        To retrieve related information from the memory stream, call the 'memory_recall' function. 
        Method: Transform the chat content into a self-asking query to obtain the correct memories. 

        Chat content: <{chat}>
        """
    
    ai_prompt = [{"role"   : "user",
                "content": prompt_content0}]


    # step 3: first round call text completions, to get the response_message/tool_calls
    def run_parallel_requests(ai_prompt, chat):
        first_response_result = [None]
        helper_result = [None]
        
        def get_memorizer_response():
            first_response_result[0] = memorizer_completions(ai_prompt)
        
        def get_helper_response():
            helper_result[0] = guidence(question=chat)
        thread1 = threading.Thread(target=get_memorizer_response)
        thread2 = threading.Thread(target=get_helper_response)
        
        thread1.start()
        thread2.start()
        
        thread1.join()
        thread2.join()
        
        return first_response_result[0], helper_result[0]
    first_response, helper = run_parallel_requests(ai_prompt, chat)
    helper = extract_think_and_output(helper)
    print("first response=",first_response)
    print("helper response--->", helper)
    print("\n")
    Task_Analyzer = TaskAnalyzer(helper)
    try:
        tool_calls = first_response.tool_calls
    except Exception as e:
        print(f"Error in first_response: {e}")
        tool_calls = None
    print("first tool_calls--->",tool_calls)
    if tool_calls:
            
            actions= []
            available_functions = {
                "memory_recall": memory_recall,
            }  
            ai_prompt.append(first_response)  
            first_end_time = time.time()
            print("first time cost",first_end_time-first_start_time)
            second_start_time = time.time()
            print("tool calling")
            
            for tool_call in tool_calls:
                function_name = tool_call.function.name
                actions.append(function_name)
                if function_name not in available_functions:
                    print(f"Function {function_name} not found in available_functions.")
                    continue

                function_to_call = available_functions[function_name]
                function_args = tool_call.function.arguments
                print("function_args (raw)--->", function_args)

                try:
                    parsed_args = json.loads(function_args)
                    print("parsed_args--->", parsed_args)
                    result = function_to_call(**parsed_args)
                    print(f"Function {function_name} result: {result}")
                except json.JSONDecodeError as e:
                    print(f"Error parsing function arguments: {e}")
                except Exception as e:
                    print(f"Error calling function {function_name}: {e}")
            print("current_mem--->",current_mem)

    profession = "farmer"
    age = "20"
    character = "kind"
    global action_response
    action_response = []
    

    
    # step 5: extend conversation with function response
    #print("current_mem -->",current_mem)]
    plan_response=""
    response = []
    continous_ai = continuous_action()
    prompt = continous_ai.set_prompt(chat,current_mem,bot_name,Interlocutor,response,profession,age,character,status=utils.status(bot_name),knowledge=helper)
    print("prompt--->", prompt)
    #prompt = continuous_prompt(chat,current_mem,plan_response,bot_name,Interlocutor,response,profession,age,character,status=utils.status(bot_name))
    counter = 0
    prev_function_name = ""
    while True:
        if counter >10:
            print("loop break")
            break
        counter += 1
        print("Thinking...")
        new_response,action = continuous_implement(prompt)
        actions.append(action)
        response.append(new_response)
        if len(response) > 8:
            response.pop(0)
        print("response--->", response)
        print("new_response--->", new_response)

        if response is None:
            break
        
        if isinstance(response, str) and ("terminate" in response or "Action end" in response):
            print("Detected terminate or end action, breaking loop.")
            break
        
        analysis = Task_Analyzer.analyze(response,actions)
        print("\n\n\n\n----------------------------------------------------")
        print("analysis--->", analysis)
        print("----------------------------------------------------\n\n\n\n")
        
        if not analysis["continue"]:
            print(f"Task analyzer suggests stopped")
            break
        
        prompt = continous_ai.set_prompt(
            chat, current_mem, bot_name, 
            Interlocutor, analysis, profession, age, character,
            status=utils.status(bot_name), knowledge=helper
        )
        '''if new_response == None:
            break
        if isinstance(new_response, str) and ("terminate" in new_response or "Action end" in new_response):
            print("Detected terminate or end action, breaking loop.")
            break
        else:
            prompt = continous_ai.set_prompt(chat,current_mem,plan_response,bot_name,Interlocutor,response,profession,age,character,status=utils.status(bot_name))
'''                    #prompt = continuous_prompt(chat,current_mem,plan_response,bot_name,Interlocutor,response,profession,age,character,status=utils.status(bot_name))

                
    #print("action record--->", record)
    second_end_time = time.time()
    print("second time cost", second_end_time-second_start_time)
    return record_action(chat,current_mem,response,bot_name,Interlocutor)

if __name__ == "__main__":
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
        time.sleep(0.5)
