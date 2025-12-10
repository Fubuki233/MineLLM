import object.utils.ai as ai
import object.utils.memory_stream.memory_stream as ms
import object.utils.mission_planner as mp
from object.utils.uploadimg import init_api,get_data
from concurrent.futures import ThreadPoolExecutor
from  object.utils.implement import implementation
import time, threading ,os,json
import asyncio
from object.utils.args import memory_path,botname,log_file_path



async def add_memory(mem,action):
     print(
            f"Adding memory: {action}"
     )
     new_mem = mem.add(action[0], bot_name, metadata={"category": action[1]})
     print("new_mem--->",new_mem)
     return new_mem

async def natural_lang_save(natural_lang): 
    if natural_lang[0] != "None":
        data={}
        timestamp = time.time()
        data["Time"] = timestamp
        data["natural_lang"] = natural_lang[0]
        data["id"] = natural_lang[1]
        if not os.path.exists(f"{memory_path}{bot_name}.txt"):
            os.makedirs(os.path.dirname(log_file_path), exist_ok=True)
            with open(f"{memory_path}{bot_name}.txt", "w", encoding="utf-8") as log_file:
                log_file.write("")
        with open(f"{memory_path}{bot_name}.txt", "a") as log_file:
            log_file.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")


def task_init(bot_name1="alex",Interlocutor="system"):
    task_data = mp.ai_schedule()
    print(task_data)
    planner = mp.TaskPlanner(bot_name1)
    for task in task_data:
        new_task = mp.Task(
            bot_name=bot_name1,
            interlocutor=Interlocutor,
            name=task["action"],
            priority=task["priority"],
            time_slot=task["hour"]
        )
        planner.add_task(new_task)

    print("tasks:", planner.get_task())
    return planner



async def async_run(func_list):
    with ThreadPoolExecutor() as pool:
        tasks = []
        for func, args_list in func_list.items():
            for args in args_list:
                if not isinstance(args, (list, tuple)):
                    raise ValueError(f"Arguments for {func} must be a list or tuple, got {type(args)}")
                tasks.append(asyncio.get_event_loop().run_in_executor(pool, func, *args))

        results = await asyncio.gather(*tasks)
        return results    

def direct_contorl(chat,Interlocutor):
            new_task = mp.Task(
            bot_name=bot_name,
            name=chat,
            priority=10,
            time_slot=-1,
            interlocutor = Interlocutor
        )
            implement.run(new_task.get_name(), new_task.get_interlocutor())

if __name__ == "__main__":
    img_thread = threading.Thread(target=init_api, daemon=True)
    img_thread.start()
    chat = "" 
    chat_thread = threading.Thread(target=ai.monitor_chat, args=(log_file_path,), daemon=True)
    chat_thread.start()
    bot_name = botname
    planner = task_init(bot_name) 
    implement = implementation(bot_name)
    print("Ready!")
    
    schedule_tasks_thread = threading.Thread(target=mp.schedule_tasks_sync, args=(planner,implement,), daemon=True)
    schedule_tasks_thread.start()
    data_previous = {}
    while True:
        data = get_data()
        if data != {} and data_previous != data:
            data_previous = data
            print("data:",data)
            chat = data["command"]+" "+data["object_name"]
            direct_contorl_thread = threading.Thread(target=direct_contorl, args=(chat,"system",), daemon=True)
            direct_contorl_thread.start()
        chat,Interlocutor=ai.get_chat()
        if chat.find(bot_name) != -1 and chat.find(f"<{bot_name}>") < 0:
            
            direct_contorl_thread = threading.Thread(target=direct_contorl, args=(chat,Interlocutor,), daemon=True)
            direct_contorl_thread.start()
        ai.rst_chat()
        time.sleep(0.1)