# metraj-agent

An AI agent that reads AutoCAD drawings (DXF), figures out which layers matter, measures them, and writes a quantity takeoff (_metraj_) to Excel. You ask in plain language, and it decides which tools to call.

Built by a civil engineering student to automate one of the most repetitive tasks in construction: counting and measuring elements on drawings by hand.

## What it does

```
You: Measure the walls in sample_plan.dxf and save the result to Excel.
→ list_layers     finds DUVAR, KAPI
→ measure_layer   DUVAR = 44.0 m, KAPI = 1.0 m
→ write_excel     metraj.xlsx
```

On real drawings, layer names are often meaningless (`030-05`, `YAZI020-05`...). So the agent first looks at **what each layer contains**, not what it is called. On a real structural drawing with 27 layers, it:

- separated text, dimension and table layers from drawing geometry,
- grouped geometry into concrete, formwork and rebar layers,
- noticed that `YAZI020-05` ("yazı" = text) contains no text at all, only lines, so it is probably geometry despite its name,
- marked layers it could not classify as uncertain instead of guessing silently.

## How it works

The agent is a loop around the Claude API with tool calling (no frameworks):

1. The user's request goes to the model together with a list of available tools.
2. The model either answers or asks to call a tool.
3. Python runs the tool and sends the result back.
4. Repeat until the model gives a final answer.

| Tool              | What it does                                                                                                         |
| ----------------- | -------------------------------------------------------------------------------------------------------------------- |
| `list_layers`     | Lists the layers in a DXF file                                                                                       |
| `describe_layers` | Counts entity types per layer (LINE, TEXT, DIMENSION, CIRCLE...) so the agent can classify layers with unclear names |
| `measure_layer`   | Total length of all LINE and LWPOLYLINE entities on a layer                                                          |
| `write_excel`     | Writes the results to an `.xlsx` file                                                                                |

Business logic (measuring, file handling) lives in plain Python functions. The model only decides **which** tool to use and **when**.

## Project structure

```
agent.py          agent loop + tool definitions
measure.py        list_layers, describe_layers, measure_layer
report.py         write_excel
make_sample.py    generates sample_plan.dxf with known answers
test_measure.py   pytest tests
```

## Setup

```bash
git clone https://github.com/toprakinc/metraj-agent.git
cd metraj-agent
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file with your Anthropic API key:

```
ANTHROPIC_API_KEY=your_key_here
```

Run the agent:

```bash
python agent.py
```

## Tests

The sample plan has known answers (walls = 44.0 m, door = 1.0 m), so the measuring tools are tested against them:

```bash
pytest -v
```

## Limitations

- Measures lengths only (LINE, LWPOLYLINE). No areas, volumes or rebar tonnage yet.
- Entities inside blocks (INSERT) are not measured.
- Works with DXF. DWG files must be converted first (e.g. with ODA File Converter).

## Roadmap

- Areas and concrete volumes
- Rebar tables and total tonnage
- A desktop app with a chat box, so an engineer can ask for any takeoff in their own format
