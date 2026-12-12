import argparse
import sys

from domyeon.checks import find_problems
from domyeon.draw import draw_plan
from domyeon.models import PlanFileError, load_layout


def main():
    parser = argparse.ArgumentParser(description="Draw a floor plan from JSON. Sizes are in metres.")
    parser.add_argument("input", help="plan file (.json)")
    parser.add_argument("-o", "--output", default="plan.png", help="image file")
    args = parser.parse_args()

    try:
        layout = load_layout(args.input)
    except PlanFileError as error:
        sys.exit(str(error))

    for problem in find_problems(layout):
        print(f"Warning: {problem}")

    draw_plan(layout, args.output)
    print(f"Saved {args.output}")


if __name__ == "__main__":
    main()
