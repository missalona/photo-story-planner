"""The model here is a pretend one: the real Claude library talks to a small function and not to the internet.

So these tests need no key and cost nothing.
"""
import json

import anthropic
import httpx2
import pytest

from photo_story.pairs import waiting
from photo_story.planner import STYLES, cost_of, plan_pair

PHOTOS = ["baby", "school"]
PAIR = ("baby", "school")
CARDS = {"baby": "A baby asleep in a crib.", "school": "A girl of 7 at the gate of a school, with a red bag."}
GOOD = {"reason": "The places are different.", "style": "push in", "movement": "The camera moves slowly to the crib."}


def pretend(answer=GOOD, stop_reason="end_turn", status=200, seen=None):
    """A Claude client that always gets the same answer. `seen` collects what was sent."""
    def reply(request):
        if seen is not None:
            seen.append(json.loads(request.content))
        if status == "silent":
            raise httpx2.ReadTimeout("no answer", request=request)
        if status != 200:
            return httpx2.Response(status, json={"type": "error", "error": {"type": "error", "message": "pretend"}})
        text = answer if isinstance(answer, str) else json.dumps(answer)
        return httpx2.Response(200, json={
            "id": "msg_1", "type": "message", "role": "assistant", "model": "claude-haiku-5-5",
            "content": [{"type": "thinking", "thinking": "", "signature": "x"}, {"type": "text", "text": text}],
            "stop_reason": stop_reason, "stop_sequence": None,
            "usage": {"input_tokens": 1000, "output_tokens": 200},
        })
    http = anthropic.DefaultHttpxClient(transport=httpx2.MockTransport(reply))
    return anthropic.Anthropic(api_key="pretend", max_retries=0, http_client=http)


def without(field):
    return {name: value for name, value in GOOD.items() if name != field}


def test_a_good_answer_is_saved_with_its_style_movement_reason_and_cost():
    plans, outcome = plan_pair(pretend(), {}, PAIR, CARDS)
    assert plans == {PAIR: {**GOOD, "cost": pytest.approx(0.0002)}}
    assert outcome.status == "planned"
    assert waiting(PHOTOS, plans) == []


@pytest.mark.parametrize("answer", [
    {**GOOD, "style": "fly over the city"},
    without("style"), without("movement"), without("reason"),
    {**GOOD, "movement": "  "},
    {**GOOD, "reason": 7},
    {**GOOD, "style": ["cut"]},
    "this is not JSON",
    "[]",
], ids=["unknown style", "no style", "no movement", "no reason", "empty movement", "number", "list", "not JSON", "not a form"])
def test_a_bad_answer_is_not_saved_but_its_cost_is_counted(answer):
    before = {("school", "army"): "an older plan"}
    plans, outcome = plan_pair(pretend(answer), before, PAIR, CARDS)
    assert plans == {("school", "army"): "an older plan"}
    assert outcome.status == "try again"
    assert outcome.cost == pytest.approx(0.0002)
    assert waiting(PHOTOS, plans) == [PAIR]


@pytest.mark.parametrize("stop_reason", ["max_tokens", "refusal", "schema_enforcement_failed"])
def test_an_answer_that_did_not_end_well_is_not_saved(stop_reason):
    plans, outcome = plan_pair(pretend(stop_reason=stop_reason), {}, PAIR, CARDS)
    assert (plans, outcome.status) == ({}, "try again")


@pytest.mark.parametrize("status", ["silent", 429, 500, 529])
def test_when_the_model_does_not_answer_nothing_changes(status):
    before = {("school", "army"): "an older plan"}
    plans, outcome = plan_pair(pretend(status=status), before, PAIR, CARDS)
    assert plans == {("school", "army"): "an older plan"}
    assert (outcome.status, outcome.cost) == ("try again", 0)


def test_a_wrong_key_is_our_mistake_and_is_not_hidden_as_try_again():
    with pytest.raises(anthropic.AuthenticationError):
        plan_pair(pretend(status=401), {}, PAIR, CARDS)


def test_the_request_has_both_cards_in_order_and_only_the_known_styles():
    seen = []
    plan_pair(pretend(seen=seen), {}, PAIR, CARDS)
    [request] = seen
    question = request["messages"][0]["content"]
    assert question.index(CARDS["baby"]) < question.index(CARDS["school"])
    schema = request["output_config"]["format"]["schema"]
    assert schema["properties"]["style"]["enum"] == list(STYLES)
    assert "cut" in STYLES
    assert set(schema["required"]) == {"reason", "style", "movement"}


def test_the_cost_of_a_million_tokens_is_the_price_in_the_architecture():
    assert cost_of("claude-haiku-5-5", 1_000_000, 0) == pytest.approx(0.10)
    assert cost_of("claude-haiku-5-5", 0, 1_000_000) == pytest.approx(0.50)
    with pytest.raises(ValueError, match="price"):
        cost_of("a-model-without-a-price", 1, 1)


def test_a_model_without_a_price_is_refused_before_anything_is_sent():
    seen = []
    with pytest.raises(ValueError, match="price"):
        plan_pair(pretend(seen=seen), {}, PAIR, CARDS, model="a-model-without-a-price")
    assert seen == []
