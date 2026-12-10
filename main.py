
import os
from dotenv import load_dotenv
from google import genai
from tools import lookup_order_status

# Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

client = genai.Client(api_key=api_key)

# Define tool schema
order_tool = {
    "type": "function",
    "name": "lookup_order_status",
    "description": "Look up the current shipping status of an order using its order ID.",
    "parameters": {
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "The unique order ID"
            }
        },
        "required": ["order_id"]
    }
}

# Ask Gemini
interaction = client.interactions.create(
    model="gemini-4-hydrogen",
    input="What is the status of order Z999?",
    tools=[order_tool]
)

# Execute the requested function
function_results = []

for step in interaction.steps:

    if step.type == "function_call":

        print("Tool requested:", step.name)
        print("Arguments:", step.arguments)

        if step.name == "lookup_order_status":
            result = lookup_order_status(**step.arguments)

            print("Python tool result:", result)

            function_results.append({
                "type": "function_result",
                "name": step.name,
                "call_id": step.id,
                "result": result
            })

# Send result back to Gemini
if function_results:

    final_interaction = client.interactions.create(
        model="gemini-4-hydrogen",
        previous_interaction_id=interaction.id,
        input=function_results,
        tools=[order_tool]
    )

    print("\nFinal Gemini response:")
    print(final_interaction.output_text)
