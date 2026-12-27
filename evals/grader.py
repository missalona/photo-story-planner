"""Check one answer of the planner against the rules of its case. There is no AI in this file."""

import re
from pathlib import Path

import yaml

CASES = Path(__file__).with_name("cases.yaml")


def load_cases(path=CASES):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def grade(case, answer):
    """Return the list of problems. An empty list means that the answer passed."""
    if answer is None:
        return ["there is no good answer to check"]
    problems = []
    if answer["style"] not in case["styles"]:
        problems.append(f"the style is {answer['style']}, and it should be {' or '.join(case['styles'])}")
    for word in case.get("never") or []:
        if _has(answer["movement"], word):
            problems.append(f"the movement says \"{word}\"")
    needed = case.get("mention") or []
    if needed and not any(_has(answer["movement"], word) for word in needed):
        problems.append(f"the movement does not mention: {' or '.join(needed)}")
    return problems


def _has(text, word):
    """Is there a word in the text that starts like this? "walk" finds "walks" and "walking", but not "sidewalk"."""
    return re.search(r"\b" + re.escape(word), text, re.IGNORECASE) is not None
