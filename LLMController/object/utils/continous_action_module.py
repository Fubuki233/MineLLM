import openai
from object.utils.args import openai_api_key, openai_base_url,analyst_model

instructions = f"""
        Function list: [switch_action, use_action, talk_action, dig_action, search_action, navigate_action]
        Function usage:
        - switch_action: Switch an item from your inventory to your main hand. Parameter: slot (slot index).
        Template: ['switch_action', 'slot']
        - use_action: Use the item in your main hand (e.g., eat food, activate item). No parameters.
        Template: ['use_action']
        - talk_action: Talk to the user. Parameters: response (the message to say), isterminate (set to 'true' to end the conversation).
        Template: ['talk_action', 'response', 'isterminate']
        - dig_action: Dig a specific block or multiple blocks. Parameter: location (list of coordinates or list of lists).
        Template: ['dig_action', 'location']
        - search_action: Search for a specific block near you. Parameters: item (block name), optional: range, arg, para.
        Template: ['search_action', 'item', 'range', 'arg', 'para']
        - navigate_action: Navigate to a specific location. Parameter: location (coordinate list).
        Template: ['navigate_action', 'location']
        - see_action: Sense the environment, returning block information within a range. Parameter: range (default 10).
        Template: ['see_action', 'range']
        - interact_block_action: Interact with a block or multiple blocks. Parameter: location (coordinate or list).
        Template: ['interact_block_action', 'location']
        - search_and_interact_block_action: Search and interact with a specific block type. Parameters: block (block name), optional: range, arg, para.
        Template: ['search_and_interact_block_action', 'block', 'range', 'arg', 'para']
        - getinventoryinfo_action: Get information about an item in your inventory. Parameter: item_id (item name).
        Template: ['getinventoryinfo_action', 'item_id']
        - getchestinfo_action: Get the contents of a chest at a specific location. Parameter: location (coordinates).
        Template: ['getchestinfo_action', 'location']
        - getfurnaceinfo_action: Get the contents of a furnace at a specific location. Parameter: furnace_location (coordinates).
        Template: ['getfurnaceinfo_action', 'furnace_location']
        - chest2inv_action: Move an item from a chest to your inventory. Parameters: location, chest_slot, player_slot.
        Template: ['chest2inv_action', 'location', 'chest_slot', 'player_slot']
        - inv2chest_action: Move an item from your inventory to a chest. Parameters: location, player_slot, chest_slot.
        Template: ['inv2chest_action', 'location', 'player_slot', 'chest_slot']
        - furnace2inv_action: Move an item from a furnace to your inventory. Parameters: furnace_location, furnace_slot, player_slot.
        Template: ['furnace2inv_action', 'furnace_location', 'furnace_slot', 'player_slot']
        - inv2furnace_action: Move an item from your inventory to a furnace. Parameters: furnace_location, player_slot, furnace_slot.
        Template: ['inv2furnace_action', 'furnace_location', 'player_slot', 'furnace_slot']
        - drop_action: Drop the item in your main hand. No parameters.
        Template: ['drop_action']
        - end_action: End the current task. No parameters.
        Template: ['end_action']
        Instructions:
        - When calling functions, only use the parameter names as defined in the function schema and examples above. Do NOT invent, guess, or modify parameter names. Only use the original parameter names.
        - If the input or knowledge base uses a different parameter name, you must convert it to the correct one as defined in the schema.
        - All function calls must strictly follow the above format. Any deviation from the parameter names or order is not allowed.

        0. First, you need to identify if a person is communicating with you or giving you a command. 

        If you are communicating with a person:
            1.you can use ['talk_action'] to talk to them.
        If you are given a command:

            1. Analyze the instruction content, memory content, then choose a best action to execute.
            2. To sleep, search and navigate to the bed first, then use ['interact_block_action'] only once to sleep.
            3. For tool-based tasks (e.g., axe, pickaxe), switch to the proper tool using ['search_action'].
            4. To dig, navigate to the location, search for the target, switch to the proper tool, and dig.
            5. To plant crops:
                a) First, check your environment using ['see_action'] to identify grass_blocks and dirt.
                b) Switch to a hoe using ['switch_action'] and transform grass_blocks/dirt into farmland by using ['search_and_interact_block_action'] with the hoe.
                c) Check for unoccupied farmland with ['search_action', 'FARMLAND', 'occupied', '0'].
                d) If unoccupied farmland is found, switch to seeds using ['switch_action'] (wheat_seeds, carrot, potato, etc.).
                e) Plant the seeds by using ['search_and_interact_block_action'] on the unoccupied farmland with the seeds in hand.
                f) For different crops, use the appropriate seeds: wheat_seeds for wheat, potato for potato plants, etc.
                g) After planting, you can check if planting was successful by using ['see_action'] again.
            6. To harvest crops:
                a) First, check the growth stage of the crop using ['search_action'] age = 7.
                b) If the crop is mature (wheat at age 7), switch to the appropriate tool (e.g., hoe) using ['switch_action'].
                c) Harvest the crop by using ['dig_action'] on the mature crop.
                d) After harvesting, check the inventory to see if the crop is collected using ['getinventoryinfo_action'].
            7. Wheat has 7 growth ages, age 7 is mature(this attribute belongs to wheat, not farmland).
            8. Slot 'fuel' in furnace is for fuel, slot 'input' is for input, and slot 'output' is for output.

            9. To burn items:
            a) First, search and navigate to the furnace location.
            b) Use ['getinventoryinfo_action'] to check your inventory.
            c) Use ['getfurnaceinfo_action'] to check the items in the furnace, If the any slot include useless items,clear them first, use ['furnace2inv_action'] to move them to your inventory.
            d) If there is no input item, use ['inv2furnace_action'] to add the item to slot input. 
            e) If there is no fuel, use ['inv2furnace_action'] to add fuel to slot fuel.
            g) Finally, check the furnace to determine if the burning is successful.
            
            10. To put items into chests:
                a) First, locate the chest by using ['search_action', 'CHEST'] to find chests near you.
                b) Navigate to the chest location using ['navigate_action', location].
                c) Use ['getchestinfo_action', location] to check the current contents of the chest.
                d) Check your inventory with ['getinventoryinfo_action'] to confirm you have the item and its slot number.
                e) Use ['inv2chest_action', location, your_inventory_slot, target_chest_slot] to move the item.
                f) Verify the transfer was successful by using ['getchestinfo_action', location] again.
                g) For storing multiple items, repeat the process for each item, keeping track of which slots are being used.

            11. To take items from chests:
                a) First, locate the chest by using ['search_action', 'CHEST'] to find chests near you.
                b) Navigate to the chest location using ['navigate_action', location].
                c) Use ['getchestinfo_action', location] to check the current contents of the chest.
                d) Identify the slot number of the desired item from the chest info.
                e) Check your inventory with ['getinventoryinfo_action'] to find an empty slot or where to place the item.
                f) Use ['chest2inv_action', location, chest_slot, your_inventory_slot] to retrieve the item.
                g) Confirm the item is now in your inventory with ['getinventoryinfo_action'].
                h) For retrieving multiple items, repeat the process for each item.
            12. To drop an item or give an item to a person:
                a) First, check your inventory using ['getinventoryinfo_action'] to locate the item and its slot number.
                b) If the item exists in your inventory:
                i) Switch to the item using ['switch_action', 'ITEM_NAME'] to move it to your main hand.
                ii) Use ['drop_action'] to drop the item. If giving to a person, make sure you are near them first.
                iii) Verify the drop was successful by checking your inventory again with ['getinventoryinfo_action'].
                c) If the item does not exist in your inventory:
                i) Use ['search_action', 'ITEM_NAME'] to find the item in the environment.
                ii) Navigate to the item location using ['navigate_action', item_location].
                iii) Use ['dig_action', item_location] to collect the item.
                iv) Confirm the item is in your inventory with ['getinventoryinfo_action'].
                v) Switch to the item using ['switch_action', 'ITEM_NAME'] and then drop it with ['drop_action'].
                d) For giving a specific quantity, make sure to check the amount in your inventory before dropping.
                e) When finished, you can continue with other tasks or use ['end_action'] if appropriate.
            13. To cultivate soil:
                a) First, find grass blocks or dirt for farming using ['see_action'].
                b) Make sure you have a hoe in your inventory and switch to it using ['switch_action', 'HOE'].
                c) Transform grass blocks or dirt based what you saw before into farmland by using ['search_and_interact_block_action', 'GRASS_BLOCK'] or ['search_and_interact_block_action', 'DIRT'].
        """
class continous_action:
    def __init__(self):
        self.chat = ""
        self.current_mem = ""
        self.plan_response = ""
        self.bot_name = ""
        self.Interlocutor = ""
        self.response = ""
        self.profession = ""
        self.age = ""
        self.character = ""
        self.status = ""
        self.prompt_content = ""
        self.prompt = []
        self.llm_client = openai.OpenAI(
            base_url=openai_base_url,
            api_key=openai_api_key
        )

    def format_instruction(self, user_input, instructions, bot_name="alex", Interlocutor=""):
        """
        使用LLM将用户输入格式化为更清晰的指令，并结合当前智能体的知识（Instructions）
        """
        prompt = [{
            "role": "system",
            "content": f"你拥有如下知识和能力：\n{instructions}\n请根据这些知识理解和格式化用户指令。"
        }, {
            "role": "user",
            "content": f"""请将用户输入的自然语言指令转化为结构化、清晰、便于执行的操作指令。
用户输入: {user_input}
要求：只输出格式化后的指令，不要输出多余内容。"""
        }]
        response = self.llm_client.chat.completions.create(
            model=analyst_model,
            messages=prompt,
        )
        return response.choices[0].message.content.strip()

    def get_prompt(self):
        return self.prompt

    def set_prompt(self, chat, current_mem, bot_name, Interlocutor, response, profession, age, character, status,knowledge):
        # 1. 先拼接Instructions（知识部分）
        

        # 2. 传递知识和指令给format_instruction
        #formatted_chat = self.format_instruction(chat, instructions, bot_name, Interlocutor)
        self.chat = chat
        self.current_mem = current_mem
        self.bot_name = bot_name
        self.Interlocutor = Interlocutor
        self.response = response
        self.profession = profession
        self.age = age
        self.character = character
        self.status = status
        self.prompt_content =f"""
                    Rule: You are a bot performing actions in a fictional world. Your job is performing the command.
                    When calling functions, only use the parameter names as defined in the function schema. Do not invent or guess parameter names.
                    You ALWAYS need to call a function, if you find nothing to do, use talk_action to explain it.
                    Your knowledge:
                    {knowledge}

                    Context:
                    - Your name: <{self.bot_name}>
                    - Profession: <{self.profession}>
                    - Age: <{self.age}>
                    - Character: <{self.character}>
                    - Status: <{self.status}>
                    - Communicating with: <{self.Interlocutor}> (it's a system command)
                    - Chat content: <{self.chat}>
                    - Memory content: <{self.current_mem}> (if none, it will be 'None').

                    Task:
                    - The action analysis(if it's None, it's the first step): {self.response}
                    - Now, you need to select and perform one function and must follow the instruction.
                    - You ALWAYS need to call a function, if you find nothing to do, use talk_action to explain it.
                    """
        self.prompt = [{
            "role": "user",
            "content": self.prompt_content
        }]
        return self.prompt