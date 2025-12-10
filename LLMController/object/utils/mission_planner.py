import json
import time
from datetime import datetime
import sys
import os
from object.utils.implement import implementation
import object.utils.utils as utils
from openai import OpenAI
import asyncio
from object.utils.args import openai_api_key, openai_base_url, local_model, local_base_url

class Task:
    def __init__(self,bot_name, name, priority, time_slot, dependencies=None, interlocutor="system"):
        self.bot_name = bot_name
        self.name = name
        self.priority = priority
        self.time_slot = time_slot  
        self.dependencies = dependencies or []
        self.status = "pending"
        self.interlocutor = interlocutor

    def __repr__(self):
        return f"Task(bot_name = {self.bot_name},name={self.name}, priority={self.priority}, time_slot={self.time_slot}, status={self.status})"
    def get_name(self):
        return self.name
    def get_priority(self):
        return self.priority
    def get_time_slot(self):
        return self.time_slot
    def get_status(self):
        return self.status
    def get_bot_name(self):
        return self.bot_name
    def get_dependencies(self):
        return self.dependencies
    def get_interlocutor(self):
        return self.interlocutor

class TaskPlanner:
    def __init__(self,bot_name):
        self.tasks = []
        self.bot_name = bot_name

    def rst_task(self):
        for task in self.tasks:
            if task.time_slot>0:
                task.status = "pending"
    def get_task(self):
        return self.tasks

    def get_bot_name(self):
        return self.bot_name

    def add_task(self, task):
        self.tasks.append(task)

    def get_pending_tasks(self):
        return [task for task in self.tasks if task.status == "pending"]

    def get_completed_tasks(self):
        return [task for task in self.tasks if task.status == "completed"]

    def get_next_task(self, current_time_slot):
        pending_tasks = self.get_pending_tasks()
        pending_tasks.sort(key=lambda t: t.priority, reverse=True)
        for task in pending_tasks:
            if (task.time_slot == current_time_slot or task.time_slot<0) and all(dep.status == "completed" for dep in task.dependencies):
                return task
        return None

class long_term_planning:
    def __init__(self,long_term_task_name):
        self.long_term_task_name = long_term_task_name
        self.subtasks = []
    def add_subtask(self,subtask):
        self.subtasks.append(subtask)
    def get_subtask(self):
        return self.subtasks


def get_current_time_slot(bot_name:str):
    #print(utils.status(bot_name))
    status = json.loads(utils.status(bot_name))
    current_time = status['player gameTime']
    current_hour = int(current_time.split(":")[0])
    day = status['player currentDay']
    print("Hour:", current_hour)
    print("Day:", day)
    return current_hour,day

async def schedule_tasks(planner,implement):
    prev_day = -1
    while True:
        
        current_time_slot,day = get_current_time_slot(planner.get_bot_name())
        if prev_day != day:
            prev_day = day
            planner.rst_task()
            print("New Day!")
        print(f"Current time slot: {current_time_slot}")
        next_task = planner.get_next_task(current_time_slot)
        if not next_task:
            print("No tasks available for the current time slot or all tasks are completed.")
            await asyncio.sleep(20) 
            continue

        print(f"Starting task: {next_task.name}")
        next_task.status = "in_progress"
        implement.run(next_task.get_name(), next_task.get_bot_name(), "system")
        next_task.status = "completed"
        print(f"Completed task: {next_task.name}")

        # 等待一段时间后继续检查
        await asyncio.sleep(1)

def schedule_tasks_sync(planner,implement):
    prev_day = -1
    while True:
        current_time_slot,day = get_current_time_slot(planner.get_bot_name())
        if prev_day != day:
            prev_day = day
            planner.rst_task()
            print("New Day:",day)
        print(f"Current time slot: {current_time_slot}")
        next_task = planner.get_next_task(current_time_slot)
        if not next_task:
            print("No tasks available for the current time slot or all tasks are completed.")
            time.sleep(20) 
            continue

        print(f"Starting task: {next_task.name}")
        next_task.status = "in_progress"
        implement.run(next_task.get_name(), next_task.get_interlocutor())
        next_task.status = "completed"
        print(f"Completed task: {next_task.name}")

        time.sleep(1)

'''def long_term_planning(planner, long_term_task_name, sub_tasks):
    print(f"Planning long-term task: {long_term_task_name}")
    for sub_task in sub_tasks:
        planner.add_task(sub_task)'''

def long_term_check_completions(parameter_message,client_planner,localModel,OPENLLM):
        
        response = client_planner.chat.completions.create(
            model    = localModel if client_planner is not OPENLLM else "gpt-4o",
            messages = parameter_message,
        )

        return response.choices[0].message.content

def ai_schedule():
    LocalLLM=OpenAI(
        base_url=local_base_url,
        api_key="not-needed"
    )
    OPENLLM=OpenAI(
        base_url=openai_base_url,
        api_key=openai_api_key
    )
    client_planner = OPENLLM
    localModel = local_model
    

    prompt = (
    "You are a farmer in Minecraft. Your task is to determine what actions you should perform "
    "in a single day to plant a farm of wheat, you should go to your farm and check your farm's land, plant the wheat seeds, make sure the wheat already been planted, harvest any mature wheat(age = 7) and put wheat to chest, at night, go sleep. Each action takes exactly 1 hour. "
    "You must plan your actions accurately to the specific hour. "
    "Output your response **only** in valid JSON format that can be directly parsed by a JSON loader. "
    "The format should be: "
    "[{\"action\": \"action1\", \"priority\": priority1, \"hour\": hour1}, "
    "{\"action\": \"action2\", \"priority\": priority2, \"hour\": hour2}, ...]. "
    "Explanation of parameters: "
    "- action: The action you should perform. "
    "- priority: The priority of the action (higher values indicate higher priority). "
    "- hour: The hour of the day when the action should be performed, morning is later than 8, night is later than 20 (e.g., 9). "
    "Do not include any additional text or explanation outside the JSON format(E.G. do not contain ```json,``` etc)."
)
    ai_prompt = [{
            "role": "user",
            "content": prompt
        }]
    response = long_term_check_completions(ai_prompt,client_planner,localModel,OPENLLM)
    print("response--->",(response))
    return json.loads(response)

async def main():
    implement = implementation("alex")
    task_data = ai_schedule()
    print(task_data)

    planner = TaskPlanner("alex")
    for task in task_data:
        new_task = Task(
            bot_name="alex",
            name=task["action"],
            priority=task["priority"],
            time_slot=task["hour"]
        )
        planner.add_task(new_task)

    print("tasks:", planner.get_task())

    await schedule_tasks(planner,implement)

if __name__ == "__main__":
    
    asyncio.run(main())