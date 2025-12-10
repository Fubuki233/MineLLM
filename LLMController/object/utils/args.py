import os

openai_api_key = os.getenv("OPENAI_API_KEY", "sk-tE3K9bIECCOOdV8IJRCd1XeX30BPpErrlMAHjDn8UhSNdeNS")
openai_base_url = os.getenv("OPENAI_BASE_URL", "https://xiaoai.plus/v1")
local_base_url = os.getenv("LOCAL_BASE_URL", "http://localhost:11434/v1")
rag_base_url = os.getenv("RAG_BASE_URL", "http://localhost/api/v1")
local_model = "qwen3:latest"
analyst_model = "gpt-4o"
plan_model = "gpt-4o"
memorizer_model = "gpt-4o"
operator_model = "gpt-4o"
memory_path = "/home/zyh/MC/py/object/memory/"
botname = "alex"
log_file_path = "/home/zyh/MC/1.20.1/logs/latest.log"
chatid = "e47d8268207311f0a8300242ac120006"
rag_token = "ragflow-Y2YzE2OGI2MjBjZTExZjA5OTYxMDI0Mm"