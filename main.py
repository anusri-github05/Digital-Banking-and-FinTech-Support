import os
import json
import traceback
import requests
from dotenv import load_dotenv

from tools import get_answer
from memory import load_memory, save_memory
from prompts import SYSTEM_PROMPT

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = "openrouter/auto"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# -----------------------------
# Tool Schema
# -----------------------------
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_answer",
            "description": "Answer banking and fintech questions from the knowledge base.",
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": "User's banking or fintech question"
                    }
                },
                "required": ["question"]
            }
        }
    }
]

# -----------------------------
# Tool Mapping
# -----------------------------
TOOL_FUNCTIONS = {
    "get_answer": get_answer
}


# -----------------------------
# Call OpenRouter
# -----------------------------
def call_llm(messages):
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MODEL,
        "messages": messages,
        "tools": TOOLS
    }

    response = requests.post(
        OPENROUTER_URL,
        headers=headers,
        json=payload,
        timeout=15
    )

    response.raise_for_status()
    return response.json()


# -----------------------------
# Execute Tool
# -----------------------------
def run_tool(tool_call):
    print("\nTOOL CALL:", tool_call)
    tool_name = tool_call["function"]["name"]
    tool_args = json.loads(tool_call["function"]["arguments"])
    print("TOOL ARGUMENTS:", tool_args)

    if tool_name not in TOOL_FUNCTIONS:
        return f"Tool '{tool_name}' not found."

    result = TOOL_FUNCTIONS[tool_name](**tool_args)
    print("TOOL RESULT:", result)
    return str(result)


# -----------------------------
# Agent Loop (With Conversational Memory and API Fallback)
# -----------------------------
def agent_loop(user_input, chat_history=[]):
    # Prepare messages with system prompt
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]
    
    # Append recent chat history for context
    for msg in chat_history[-6:]:
        messages.append({
            "role": msg["role"],
            "content": msg["content"]
        })
        
    messages.append({
        "role": "user",
        "content": user_input
    })

    try:
        # Call the LLM
        result = call_llm(messages)
        message = result["choices"][0]["message"]
        messages.append(message)

        # Check for tool call trigger
        if message.get("tool_calls"):
            for tool_call in message["tool_calls"]:
                tool_result = run_tool(tool_call)
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call["id"],
                    "name": tool_call["function"]["name"],
                    "content": tool_result
                })
            
            # Get final response after injecting tool findings
            second_result = call_llm(messages)
            final_answer = second_result["choices"][0]["message"].get("content")
            if final_answer is None:
                final_answer = "I apologize, but I couldn't retrieve that info from our database. Please try rephrasing your request."
            return final_answer
        else:
            final_answer = message.get("content")
            if final_answer is None:
                final_answer = "I apologize, but I couldn't retrieve that info from our database. Please try rephrasing your request."
            return final_answer

    except Exception as e:
        print(f"OpenRouter Error: {str(e)}. Falling back to local search.")
        # Fallback to local RAG lookup
        local_ans = get_answer(user_input)
        
        # Format output as a polite agent response
        if local_ans != "I'm sorry, I couldn't find an answer in my knowledge base. Please contact customer support.":
            return f"According to our banking guides: {local_ans}\n\nPlease let me know if there's anything else I can clarify!"
        else:
            # Check if this is a follow-up query
            is_followup = any(w in user_input.lower() for w in ["what to do", "tell me", "explain", "how", "steps", "details"])
            # Fallback message
            return (
                "I apologize, but I couldn't locate a direct match for that issue in our database. "
                "For further assistance, please contact us directly at support@bank.com."
            )


# -----------------------------
# Main CLI loop
# -----------------------------
if __name__ == "__main__":
    print("\nDigital Banking & FinTech AI Agent (CLI)")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("You: ")
        if user_input.lower() == "exit":
            break

        try:
            answer = agent_loop(user_input)
            print("\nAgent:")
            print(answer)
            print()
        except Exception:
            traceback.print_exc()