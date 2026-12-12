# domyeon-ai

Draw building floor plans (도면) from sizes and requirements. Written in Python.

**Status:** early version. It draws a floor plan from a JSON file. AI layout generation is planned.

## Run

    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python main.py examples/house.json -o plan.png

## Test

    python -m pytest

## Roadmap

- [x] Draw a building and rooms from JSON
- [ ] Check that rooms fit and do not overlap
- [ ] Generate layouts with AI from requirements
- [ ] Read a design reference image
- [ ] Doors, windows and DXF export

> Drawings are concepts only. Have a licensed architect review them before construction.
