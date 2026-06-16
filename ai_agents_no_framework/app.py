from ast import Not
import tomllib as toml
import re
import httpx
import json


HTTPX_DEFAULT_TIME_OUT=120.0

"""
- Load the LLM Model Configuration from toml file.
"""
def get_config_properties(config_file_location:str):
    with open(config_file_location, "rb") as f:
        config_properties = toml.load(f)
    return config_properties

"""
Function for Calcuate Expression
"""
def calculate_expression(expression:str) -> str:
    safe_exp = re.sub(r'[^0-9+\*/(). \-]', '', expression)
    if safe_exp.strip() == "":
        return None
    try:
        return eval(safe_exp)
    except Exception as e:
        print(f'Error occured while processing the Expression: {expression}')
        return None
"""
Knowledge Base
"""
knowledge_base = {
    "python": "Python is a programming language known for its readability.",
    "openai": "OpenAI is the company that created ChatGPT.",
    "ai": "AI stands for Artificial Intelligence, which simulates human intelligence."
}

"""
#This is just SIMULATION for knowledge retrieval
Function for search in KB
"""
def search_kb(query) -> str:
    q = query.lower()
    for key,value in knowledge_base.items():
        if key in q:
            return value
    return None


"""
Process the user input and check wheather needs to Call Tool or Not.
Using Basic Chat Completion API
"""
def decide_tool_call(user_query:str,model_config):
    base_url = model_config["model-config"]["base-url"]
    model_name = model_config["model-config"]["model"]
    finalURL:str = f"{base_url}/api/chat"
    payload = {
        "model":model_name,
        "messages":[
            {
                "role":"system",
                "content":"You're an AI assistant. Based on the user's message, decide which tool to use: 'calculator', 'knowlege_search' or 'none' Respond ONLY with a JSON object like this: { \"tool\": \"calculator\", \"input\": \"5 * (4 + 3)\" } or { \"tool\": \"none\", \"input\": \"Hello!\" }"
            },
            {
                "role": "user",
                "content": user_query
            }
        ],
        "stream": False
    }

    response = httpx.post(finalURL, json=payload, timeout=HTTPX_DEFAULT_TIME_OUT)

    print(f"Status Code: {response.status_code}")
    try:
        json_data = response.json()
        print("##################------------------------########################")
        print(f"Response result: {json_data}")
        print("##################------------------------########################")
        return json_data
    except Exception as e:
        json_data = None
        print('Error occured while getting Response from LLM Model')
        return json_data

def user_query(user_input:str,config) -> str:
    result = decide_tool_call(user_input,config)
    if result != None:
        data = result['message']
        if data != None:
            content = json.loads(data['content'])
            tool_name = content['tool']
            input = content['input']
            if tool_name == 'calculator':
                print('Tool Call calculate_expression')
                return calculate_expression(input)
            elif tool_name == 'knowledge_search':
                print('Tool Call search_kb')
                return search_kb(input)
            else:
                print('Unable to process your requuest at this time')
                return None
    else:
        return  "Unable to process your request, Please try again later or validate your input :)" 

# Application Runner
print("Welcome! Ask me anything. Type 'quit' to stop.")
config = get_config_properties('config.toml')
while True:
    user_input = input("You: ")
    if user_input.lower() == "quit":
        print("Agent: Goodbye!")
        break
    print("Agent:", user_query(user_input,config))