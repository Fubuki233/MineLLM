operator_function = [
        {
            "type": "function",
            "function": {
                "name": "navigate_action",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {
                            "type": "array",
                            "description": "Location of target block, dimension is 3. Used only for navigate.",
                            "items": {
                                "type": "number"
                            }
                        }
                    },
                    "required": ["location"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "search_action",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "item": {
                            "type": "string",
                            "description": "<item> must be in English and exist in Minecraft."
                        },
                        "range": {
                            "type": "number",
                            "description": "range of search, default is 10."
                        },
                        "arg": {
                            "type": "string",
                            "enum": ["age", "moisture", "open","facing","occupied"],
                            "description": "Additional arg for block data, e.g. age."
                        },
                        "para": {
                            "type": "string",
                            "description": "parameter of the arg, e.g. 7."
                        }
                    },
                    "required": ["item"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "dig_action",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {
                            "type": "array",
                            "description": "Location of target block(s) to dig.",
                            "items": {
                                "type": "number"
                            }
                        }
                    },
                    "required": ["location"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "talk_action",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "response": {
                            "type": "string",
                            "description": "This is the talking content in a conversation, you need to talk that correspond to your self-information."
                        },
                        "isterminate": {
                            "type": "string",
                            "description": "if you want to terminate the conversation, please set this to true.(When all the job is done, you can set this to true.)"
                        }
                    },
                    "required": ["response","isterminate"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "use_action",
                "parameters": {
                    "type": "object",
                    "properties": {
                    },
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "interact_block_action",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {
                            "type": "string",
                            "description": "Location of target block(s) to interact. you can use this function in order to: place block/interact block"
                        }
                    },
                    "required": ["location"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "search_and_interact_block_action",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "block": {
                            "type": "string",
                            "description": "the block you want to search and interact."
                        },
                        "range": {
                            "type": "string",
                            "description": "the range of search, default is 10."
                        },
                        "arg": {
                            "type": "string",
                            "enum": ["age", "moisture", "open","facing","occupied"],
                            "description": "Additional arg for block data, e.g. age."
                        },
                        "para": {
                            "type": "string",
                            "description": "parameter of the arg, e.g. 7."
                        }
                    },
                    "required": ["block"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "switch_action",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "slot": {
                            "type": "string",
                            "description": "switch a item in your backpack to your main hand."
                        }
                    },
                    "required": ["slot"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "see_action",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "range": {
                            "type": "number",
                            "description": "range of see, default is 10."
                        }
                    },
                    "required": ["item"]
                }
            }
        },
        {
    "type": "function",
    "function": {
        "name": "getchestinfo_action",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "array",
                    "description": "Location of the chest block, [x, y, z]",
                    "items": {"type": "number"}
                }
            },
            "required": ["location"]
        }
    }
        },
        {
            "type": "function",
            "function": {
                "name": "getfurnaceinfo_action",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "furnace_location": {
                            "type": "array",
                            "description": "Location of the furnace block, [x, y, z]",
                            "items": {"type": "number"}
                        }
                    },
                    "required": ["furnace_location"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "getinventoryinfo_action",
                "parameters": {
                "type": "object",
                "properties": {
                    "item_id": {
                        "type": "string",
                        "description": "The item id you want to get the information of, AIR is used for searching empty slot.",
                    }
                },
                "required": ["item_id"]
            }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "drop_action",

            }
        },
        {
        "type": "function",
        "function": {
            "name": "chest2inv_action",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "array",
                        "description": "Location of the chest block, [x, y, z]",
                        "items": {"type": "number"}
                    },
                    "chest_slot": {
                        "type": "string",
                        "description": "Slot index in the chest"
                    },
                    "player_slot": {
                        "type": "integer",
                        "description": "Slot index in the player's inventory"
                    }
                },
                "required": ["location", "chest_slot", "player_slot"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "inv2chest_action",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "array",
                        "description": "location of the chest block, [x, y, z]",
                        "items": {"type": "number"}
                    },
                    "player_slot": {
                        "type": "integer",
                        "description": "Slot index in the player's inventory"
                    },
                    "chest_slot": {
                        "type": "integer",
                        "description": "Slot index in the chest"
                    }
                },
                "required": ["location", "player_slot", "chest_slot"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "furnace2inv_action",
            "parameters": {
                "type": "object",
                "properties": {
                    "furnace_location": {
                        "type": "array",
                        "description": "Location of the furnace block, [x, y, z]",
                        "items": {"type": "number"}
                    },
                    "furnace_slot": {
                        "type": "string",
                        "description": "Slot in the furnace",
                        "enum": ["input", "output", "fuel"],
                    },
                    "player_slot": {
                        "type": "integer",
                        "description": "Slot index in the player's inventory"
                    }
                },
                "required": ["furnace_location", "furnace_slot", "player_slot"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "inv2furnace_action",
            "parameters": {
                "type": "object",
                "properties": {
                    "furnace_location": {
                        "type": "array",
                        "description": "Location of the furnace block, [x, y, z]",
                        "items": {"type": "number"}
                    },
                    "player_slot": {
                        "type": "integer",
                        "description": "Slot index in the player's inventory"
                    },
                    "furnace_slot": {
                        "type": "string",
                        "description": "Slot in the furnace",
                        "enum": ["input", "output", "fuel"],
                    }
                },
                "required": ["furnace_location", "player_slot", "furnace_slot"]
            }
        }
    },{
        "type": "function",
        "function": {
            "name": "end_action",
            "parameters": {
                "type": "object",
                "properties": {
                },
            }
        }
    }
    ]

memorizer_function = [
        {
            "type"    : "function",
            "function": {
                "name": "memory_recall",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "question": {
                            "type": "string",
                        },
                    },
                    "required": ["question"],
                    
            },
        }
        }
    ]