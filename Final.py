import os
import glob

import requests

API_URL = "https://ollama.com/api/chat"
HEADERS = {"Authorization": "Bearer " + os.environ["OLLAMA_API_KEY"]}

read_file_tool_schema = {
    "type": "function",
    "function": {
        "name": "read_file",
        "description": "Use this when the user wants read a file.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "the path of the file to read"},
            },
            "required": ["path"]
        }
    }
}

write_file_tool_schema = {
    "type": "function",
    "function": {
        "name": "write_file",
        "description": "Use this when the user wants to write to a file.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "the path of the file to write to"},
                "content": {"type": "string", "description": "the content to write to the file"}
            },
            "required": ["path"]
        }
    }
}

list_files_schema = {
    "type": "function",
    "function": {
        "name": "list_files",
        "description": "Use this when the user wants to list files in the current working directory by default, or in a named directory.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "the path of the directory on which to list the files."}
            },
            "required": []
        }
    }
}

def agent(messages):
    tools = [
        read_file_tool_schema, write_file_tool_schema, list_files_schema
    ]

    payload = {
        "model": "gpt-oss:20b",
        "messages": messages,
        "stream": False,
        "tools": tools
    }
    response = requests.post(
        API_URL,
        headers=HEADERS,
        json=payload,
        timeout=300,
    )
    response.raise_for_status()
    data = response.json()
    message = data["message"]
    return message

tool_called = True
messages = [
    {"role": "user",
     "content": " id, iterate over all 10 files in the folder People in this directory, read the file, and use the Time-for-Tasks Guidelines for the MassHealth PCA Program.txt located in this directory to create a profile for every person showing how many minutes each person is predicted to receive per week, the types of services and the minimum and maximum number of minutes they could receive for each service as well as the maximum and minimum total minutes per file, putting each task on a new line. The profiles formatted with the name of the file and beneath it a list of services and their allocated time range in the same line and should be in a new file called results.txt. Make sure to create a profile for each person in the People folder and put all of the profiles in the results.txt file. The results.txt file should be created in the same directory as this script."}
]

while tool_called:
    message = agent(messages)
    print(message)
    tool_called = "tool_calls" in message

    if tool_called:
        print("tool called!")
        tool_calls = message["tool_calls"]
        tool_call = tool_calls[0]

        function_name = tool_call["function"]["name"]
        function_arguments = tool_call["function"]["arguments"]

        if function_name == "list_files":
            path = "."
            if "path" in function_arguments:
                path = function_arguments["path"]
            print(f"arguments for list_files: {path}")
            files = glob.glob(f"{path}/*")
            output = files

        if function_name == "read_file":
            path = function_arguments["path"]
            with open(path, "r") as file:
                file_content = file.read()
            output = file_content

        if function_name == "write_file":
                path = function_arguments["path"]
                content = function_arguments["content"]
                with open(path, "w") as file:
                    file_content = file.write(content)
                output = file_content

    
        tool_message = {
            "role": "tool",
            "content": f"The output of tool {function_name} is: {output}"
        }

        messages.append(tool_message)
    else:
        ai_message = {
            "role":  message["role"],
            "content": message["content"]
        }
        messages.append(ai_message)

