import argparse

from domyeon.checks import find_problems
from domyeon.draw import draw_plan
from domyeon.models import load_building


def main():
    parser = argparse.ArgumentParser(description="Draw a floor plan from JSON.")
    parser.add_argument("input", help="building description (.json)")
    parser.add_argument("-o", "--output", default="plan.png", help="image file")
    args = parser.parse_args()

    building = load_building(args.input)
    for problem in find_problems(building):
        print(f"Warning: {problem}")

    draw_plan(building, args.output)
    print(f"Saved {args.output}")


if __name__ == "__main__":
    main()
