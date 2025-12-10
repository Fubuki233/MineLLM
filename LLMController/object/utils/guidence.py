from object.utils.args import openai_api_key, openai_base_url, local_base_url, local_model, analyst_model, plan_model, memorizer_model, operator_model, memory_path, botname, log_file_path,rag_base_url,chatid ,rag_token
from object.utils.utils import  extract_think_and_output

def guidence(question:str,chat_id:str = chatid , session_id:str='92f90f05c6404e3fae9e963868264a84',):
    import requests,json
    
    print("question1:",question)
    question = get_requirements(question)
    print("question2:",question)

    url = f"{rag_base_url}/chats/{chat_id}/completions" 
    headers = {
        "Content-Type": "application/json'",
        "Authorization": f"Bearer {rag_token}"    
    }

    data = {
        "question": question,
        "stream": False,
        "session_id":session_id,
    }
    response = requests.post(url, headers=headers, json=data)
    return  json.loads(response.text)['data']['answer']


def get_requirements(text):
        from openai import OpenAI 
        localModel = local_model
        LocalLLM=OpenAI(
        base_url=local_base_url,
        api_key="not-needed"
    )
        client_translate = LocalLLM
    
        response = client_translate.chat.completions.create(
    model = localModel,
    messages=[
            {"role": "system", "content": """
    /no_think
    Extract only the core action requirements from the input. 
    Follow these rules strictly:
    1. Remove all personal pronouns, names, and identifiers (e.g., 'Alex', 'I', 'you', 'we')
    2. Convert commands into their base action form
    3. Return ONLY the essential action verbs and their objects
    4. Maintain the core intent of the request
    5. Be concise and direct

    Examples:
    Input: Alex, please go to the kitchen and get me some water
    Output: how to go to kitchen, how to get water


    Input: I want to plant these tomato seeds in the garden
    Output: how to plant tomato seeds in garden
    """},
            {"role": "user", "content": text}
        ],
        temperature=0.1
    )
        
        return extract_think_and_output(response.choices[0].message.content)


if __name__ == "__main__":
    print(guidence("alex, harvest mature wheat"))
    pass