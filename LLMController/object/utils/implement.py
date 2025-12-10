import object.utils.ai as ai
import object.utils.memory_stream.memory_stream as ms
import time, threading ,os,json
log_file_path = "/home/zyh/MC/1.20.1/logs/latest.log"
global mem,bot_name


def add_memory(mem,bot_name,action):
     print(
            f"Adding memory: {action}"
     )
     new_mem = mem.add(action[0], bot_name, metadata={"category": action[1]})
     print("new_mem--->",new_mem)
     return new_mem

def natural_lang_save(bot_name,natural_lang): 
    if natural_lang[0] != "None":
        data={}
        timestamp = time.time()
        data["Time"] = timestamp
        data["natural_lang"] = natural_lang[0]
        data["id"] = natural_lang[1]
        if not os.path.exists(f"/home/zyh/MC/py/object/memory/{bot_name}.txt"):
            os.makedirs(os.path.dirname(log_file_path), exist_ok=True)
            with open(f"/home/zyh/MC/py/object/memory/{bot_name}.txt", "w", encoding="utf-8") as log_file:
                log_file.write("")
        with open(f"/home/zyh/MC/py/object/memory/{bot_name}.txt", "a") as log_file:
            log_file.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")

class implementation:
    def __init__(self,bot_name1="alex"):
        self.bot_name1 = bot_name1
        self.mem = ms.memory_init(bot_name1)
        self.chat = ""
        
        self.Interlocutor = ""
    def run(self, chat,Interlocutor):
        
        self.chat = chat
        self.Interlocutor = Interlocutor
        self.start_time = time.time()
        print("bot_name1--->", self.bot_name1)
        print("Interlocutor--->", self.Interlocutor)
        print("Starting...")
        self.action_record = ai.LLM(self.mem, self.chat, self.bot_name1,self.Interlocutor)
        print("action--->", self.action_record)
        # la.MS(log_file_path, bot_name, action)
        mem_thread = threading.Thread(target=add_memory, args=(self.mem,self.bot_name1, self.action_record,), daemon=True)
        natural_lang_save_thread = threading.Thread(target=natural_lang_save, args=(self.bot_name1,self.action_record,), daemon=True)
        mem_thread.start()
        natural_lang_save_thread.start()
        # add_memory(mem, action)
        self.end_time = time.time()
        print("time cost", self.end_time - self.start_time)

'''
def implementation(chat,bot_name1):
    global mem
    mem = ms.memory_init()
    bot_name = bot_name1
    start_time=time.time()
    print("Starting...")
    action_record = ai.LLM(mem,chat,bot_name)
    print("action--->",action_record)
    try: natural_lang_save(action_record)
    except: print("natural_lang_save error!",action_record)
    #la.MS(log_file_path,bot_name,action)
    mem_thread = threading.Thread(target=add_memory, args=(mem,action_record,), daemon=True)
    mem_thread.start()
    #add_memory(mem,action)
    end_time=time.time()
    print("time cost",end_time-start_time)'''



