"""Tests of the grader and of the command. They use the pretend model, so they are free."""
import csv

import pytest

from evals.grader import grade, load_cases
from evals.run import main
from photo_story.planner import STYLES
from pretend import pretend

CASE = {"id": "x", "first": "A", "second": "B", "styles": ["match", "pan"], "never": ["walk"], "mention": ["bag"]}


def answer(style="match", movement="The red bag stays in the middle."):
    return {"reason": "It fits.", "style": style, "movement": movement}


def test_there_are_ten_different_cases_and_they_cover_the_rules_in_the_spec():
    cases = load_cases()
    assert len({case["id"] for case in cases}) == 10
    topics = {case["about"] for case in cases}
    assert {"a pair that should be cut", "a person who is sitting", "a person who holds a baby", "a person who is asleep"} <= topics
    for case in cases:
        assert set(case["styles"]) <= set(STYLES), case["id"]


@pytest.mark.parametrize("style", STYLES)
def test_a_planner_that_always_gives_the_same_style_gets_a_low_score(style):
    lazy = answer(style, "The camera moves to the bag.")
    assert sum(grade(case, lazy) == [] for case in load_cases()) <= 3


def test_a_good_answer_has_no_problems():
    assert grade(CASE, answer()) == []
    assert grade({**CASE, "never": None, "mention": None}, answer(movement="She walks.")) == []


def test_a_wrong_style_is_a_problem():
    assert "cut" in grade(CASE, answer(style="cut"))[0]


@pytest.mark.parametrize("movement", ["She walks with the bag.", "Walking, she holds the bag.", "The bag. WALK."])
def test_a_forbidden_word_is_a_problem_in_every_form(movement):
    assert len(grade(CASE, answer(movement=movement))) == 1


def test_a_word_that_only_contains_a_forbidden_word_is_fine():
    assert grade(CASE, answer(movement="The bag is on the sidewalk.")) == []


def test_a_missing_word_is_a_problem():
    assert "bag" in grade(CASE, answer(movement="The camera moves."))[0]


def test_no_answer_is_a_problem():
    assert grade(CASE, None) != []


def rows(path):
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def test_the_command_prints_the_score_and_the_cost_and_adds_a_row(tmp_path, capsys):
    history = tmp_path / "history.csv"
    always_cut = pretend(answer("cut", "The first photo ends."))
    assert main(["--yes"], client=always_cut, history=history) == 0
    assert main(["--yes"], client=always_cut, history=history) == 0
    printed = capsys.readouterr().out
    assert "Score: 3 of 10" in printed and "Cost: $0.0020" in printed
    first, second = rows(history)
    assert (first["score"], first["cases"], first["cost"]) == ("3", "10", "0.0020")
    assert "red-bag" in first["failed"] and "soldier-and-cake" not in first["failed"]
    assert first["prompt"] == second["prompt"]


def test_without_yes_the_command_only_says_the_price(tmp_path, capsys):
    seen = []
    assert main([], client=pretend(seen=seen), history=tmp_path / "history.csv") == 0
    assert "at most $0.0" in capsys.readouterr().out
    assert seen == [] and list(tmp_path.iterdir()) == []


def test_when_the_model_is_silent_no_score_is_written(tmp_path, capsys):
    assert main(["--yes"], client=pretend(status="silent"), history=tmp_path / "history.csv") == 1
    assert "No score" in capsys.readouterr().out
    assert list(tmp_path.iterdir()) == []


def test_a_broken_answer_counts_as_a_mistake_of_the_planner(tmp_path):
    history = tmp_path / "history.csv"
    assert main(["--yes"], client=pretend("this is not JSON"), history=history) == 0
    assert rows(history)[0]["score"] == "0"
