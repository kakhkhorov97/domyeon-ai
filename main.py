import argparse
import sys

from domyeon.checks import find_problems
from domyeon.draw import draw_plan
from domyeon.models import PlanFileError, load_layout


def main():
    parser = argparse.ArgumentParser(description="JSON 파일로 평면도를 그립니다. 숫자만 쓰면 mm로 읽습니다.")
    parser.add_argument("input", help="평면 파일 (.json)")
    parser.add_argument("-o", "--output", default="plan.png", help="저장할 이미지 파일")
    args = parser.parse_args()

    try:
        layout = load_layout(args.input)
    except PlanFileError as error:
        sys.exit(str(error))

    for problem in find_problems(layout):
        print(f"경고: {problem}")

    draw_plan(layout, args.output)
    print(f"저장했습니다: {args.output}")


if __name__ == "__main__":
    main()
