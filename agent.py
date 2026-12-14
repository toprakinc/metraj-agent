import os
from dotenv import load_dotenv
from measure import list_layers, measure_layer, describe_layers
from anthropic import Anthropic
from report import write_excel

# Read the API key from the .env file
load_dotenv()
print("Key loaded:", os.getenv("ANTHROPIC_API_KEY") is not None)
# Tool "ID cards": Claude reads these to decide which tool to call

tools = [
    {
        "name": "list_layers",
        "description": "List all layer names used in a DXF drawing. Call this first to find which layer holds the elements the user asks about (walls, doors, columns...).",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path to the DXF file, e.g. sample_plan.dxf",
                }
            },
            "required": ["path"],
        },
    },
    {
        "name": "measure_layer",
        "description": "Measure the total length of all lines and polylines on one layer of a DXF drawing. Returns a number in drawing units (meters in the sample file). Use it after you know the exact layer name from list_layers.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path to the DXF file, e.g. sample_plan.dxf",
                },
                "layer": {
                    "type": "string",
                    "description": "Exact layer name, e.g. DUVAR",
                },
            },
            "required": ["path", "layer"],
        },
    },
    # <- end of measure_layer card (already there)
    {
        "name": "write_excel",
        "description": "Write quantity takeoff results to an Excel file. Use it when the user asks for a report, a table or an Excel file. Only include numbers you got from the other tools.",
        "input_schema": {
            "type": "object",
            "properties": {
                "rows": {
                    "type": "array",
                    "description": "One entry per item",
                    "items": {
                        "type": "object",
                        "properties": {
                            "item": {
                                "type": "string",
                                "description": "Item name, e.g. Wall",
                            },
                            "layer": {"type": "string"},
                            "quantity": {"type": "number"},
                            "unit": {
                                "type": "string",
                                "description": "e.g. m, m2, adet",
                            },
                        },
                        "required": ["item", "layer", "quantity", "unit"],
                    },
                },
                "filename": {"type": "string", "description": "e.g. metraj.xlsx"},
            },
            "required": ["rows", "filename"],
        },
    },
    {
        "name": "describe_layers",
        "description": (
            "Summarize what each layer in a DXF file contains (counts of LINE, "
            "LWPOLYLINE, TEXT, DIMENSION, CIRCLE...). Use it when layer names are "
            "unclear, to tell geometry layers apart from text or dimension layers. "
            "If you are still unsure which layer is the right one, give your best "
            "guess and ask the user."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Path to the DXF file"}
            },
            "required": ["path"],
        },
    },
]  # <- end of tools list (already there)


# Read the tool name Claude asked for and run the matching Python function
def run_tool(name, tool_input):
    if name == "list_layers":
        result = list_layers(tool_input["path"])
    elif name == "measure_layer":
        result = measure_layer(tool_input["path"], tool_input["layer"])
    elif name == "write_excel":
        # Claude sends the rows and the file name inside tool_input
        result = write_excel(tool_input["rows"], tool_input["filename"])
    elif name == "describe_layers":
        return str(describe_layers(tool_input["path"]))
    else:
        return "Unknown tool: " + name

    # Claude can only receive text, so turn the result into a string
    return str(result)


# Create the client (it reads ANTHROPIC_API_KEY from the environment)
client = Anthropic()


# The conversation history: Claude only remembers what is in this list
messages = []

while True:
    # Ask the engineer for a question
    question = input("You: ")
    # Typing quit ends the program
    if question == "quit":
        break
    # Add the question to the history
    messages.append({"role": "user", "content": question})

    while True:
        # Send the whole history plus the tool cards to Claude
        response = client.messages.create(
            model="claude-haiku-5-5",
            max_tokens=2048,
            tools=tools,
            messages=messages,
        )
        # Save Claude's answer (including thinking and tool requests) to the history
        messages.append({"role": "assistant", "content": response.content})

        # If Claude did not ask for a tool, it is done
        if response.stop_reason != "tool_use":
            break

        # Run every tool Claude asked for and collect the results
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print("Calling tool:", block.name, block.input)
                result = run_tool(block.name, block.input)
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    }
                )

        # Send the results back as the user's next message
        messages.append({"role": "user", "content": tool_results})

    # Print Claude's final answer
    for block in response.content:
        if block.type == "text":
            print(block.text)
