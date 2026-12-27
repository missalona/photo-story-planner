"""Run all the evals with the real model.

    python -m evals.run          says the highest price and stops
    python -m evals.run --yes    runs, prints the score and the cost, and adds a row to history.csv
"""

import csv
import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from evals.grader import grade, load_cases
from photo_story import planner
from photo_story.limits import HOME

HISTORY = Path(__file__).with_name("history.csv")
COLUMNS = ["date", "model", "prompt", "score", "cases", "cost", "failed"]


def main(arguments, client=None, history=HISTORY):
    if client is None:
        load_dotenv()
    model = os.environ.get("PLANNER_MODEL") or planner.MODEL
    cases = load_cases()

    highest = sum(planner.most_it_can_cost(case["first"], case["second"], model) for case in cases)
    print(f"{len(cases)} cases with {model}. This costs at most ${highest:.4f}.")
    if "--yes" not in arguments:
        print("Nothing was sent. To run the evals, add --yes")
        return 0
    if client is None:
        if not os.environ.get("ANTHROPIC_API_KEY"):
            print("There is no key. Copy .env.example to .env and write the key after ANTHROPIC_API_KEY=")
            return 1
        client = planner.make_client()

    cost, failed = 0, []
    for case in cases:
        pair = ("first", "second")
        plans, outcome = planner.plan_pair(client, {}, pair, case, model)
        cost += outcome.cost
        if not outcome.cost:
            print(f"No score: the model did not answer in the case {case['id']}. Try again later. Cost until now: ${cost:.4f}")
            return 1
        answer = plans.get(pair)
        problems = grade(case, answer)
        if problems:
            failed.append(case["id"])
        print(f"\n{'FAIL' if problems else 'PASS'}  {case['id']} ({case['about']})")
        if answer:
            print(f"      {answer['style']}: {answer['movement']}")
        for problem in problems:
            print(f"      Problem: {problem}")

    score = len(cases) - len(failed)
    print(f"\nScore: {score} of {len(cases)}\nCost: ${cost:.4f}")
    _add_row(history, [datetime.now(HOME).strftime("%Y-%m-%d %H:%M"), model, _prompt_version(), score, len(cases), f"{cost:.4f}", " ".join(failed)])
    return 0


def _prompt_version():
    """A short code that changes when the instructions or the form of the answer change."""
    return hashlib.sha256((planner.INSTRUCTIONS + json.dumps(planner.SCHEMA)).encode()).hexdigest()[:8]


def _add_row(history, row):
    is_new = not history.exists()
    with open(history, "a", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        if is_new:
            writer.writerow(COLUMNS)
        writer.writerow(row)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
