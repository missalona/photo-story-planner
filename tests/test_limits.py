from datetime import datetime, timedelta, timezone

import pytest

from photo_story.album import Refused
from photo_story.limits import Limits
from photo_story.planner import most_it_can_cost, plan_album
from pretend import pretend

PHOTOS = ["baby", "school", "army"]
CARDS = {"baby": "A baby asleep in a crib.", "school": "A girl of 7 at the gate of a school.", "army": "A young woman in uniform."}
NOON = datetime(2026, 12, 27, 10, 0, tzinfo=timezone.utc)
ONE_REQUEST = most_it_can_cost(CARDS["baby"], CARDS["school"])
REAL_COST = 0.0002  # what the pretend model reports


def plan(limits, now=NOON, album="album 1", plans=None, client=None):
    return plan_album(client or pretend(), limits, album, PHOTOS, plans or {}, CARDS, now)


def spent_until(dollars, now=NOON):
    limits = Limits()
    limits.reserve("another album", dollars, now)
    return limits


def test_at_the_money_limit_nothing_is_sent_and_the_message_is_clear():
    seen = []
    limits = spent_until(1 - ONE_REQUEST / 2)
    result = plan(limits, client=pretend(seen=seen))
    assert seen == []
    assert result.plans == {}
    assert "$1" in result.message and "tomorrow" in result.message
    assert limits.plans_today("album 1", NOON) == 0


def test_when_the_limit_comes_in_the_middle_the_finished_plans_are_kept():
    seen = []
    limits = spent_until(1 - ONE_REQUEST - REAL_COST / 2)
    result = plan(limits, client=pretend(seen=seen))
    assert len(seen) == 1
    assert list(result.plans) == [("baby", "school")]
    assert "$1" in result.message
    assert limits.spent_today(NOON) <= 1


def test_a_request_that_reaches_exactly_1_dollar_is_still_allowed():
    limits = spent_until(0.75)
    limits.reserve("album 1", 0.25, NOON)
    with pytest.raises(Refused, match=r"\$1"):
        limits.reserve("album 1", 0.01, NOON)
    assert limits.spent_today(NOON) == 1


def test_the_new_day_starts_at_midnight_in_israel():
    before_midnight = datetime(2026, 12, 27, 21, 59, tzinfo=timezone.utc)  # 23:59 in Israel
    after_midnight = datetime(2026, 12, 27, 22, 1, tzinfo=timezone.utc)  # 00:01 in Israel, still the 27th in UTC
    limits = spent_until(1, before_midnight)
    assert plan(limits, before_midnight).message
    result = plan(limits, after_midnight)
    assert result.message is None
    assert len(result.plans) == 2


def test_a_fourth_plan_for_the_same_album_on_the_same_day_is_refused():
    limits, seen = Limits(), []
    for _ in range(3):
        assert len(plan(limits).plans) == 2
    with pytest.raises(Refused, match="3 times today"):
        plan(limits, client=pretend(seen=seen))
    assert seen == []
    assert limits.spent_today(NOON) == pytest.approx(3 * 2 * REAL_COST)  # the refused plan cost nothing
    assert len(plan(limits, album="album 2").plans) == 2
    assert len(plan(limits, NOON + timedelta(days=1)).plans) == 2


def test_an_album_with_nothing_to_plan_does_not_use_one_of_the_3_times():
    limits, seen = Limits(), []
    done = plan(Limits()).plans
    assert plan(limits, plans=done, client=pretend(seen=seen)).plans == done
    assert seen == []
    assert limits.plans_today("album 1", NOON) == 0


def test_after_an_answer_the_real_cost_is_counted_and_not_the_highest_one():
    limits = Limits()
    plan(limits)
    assert limits.spent_today(NOON) == pytest.approx(2 * REAL_COST)
    assert ONE_REQUEST > REAL_COST


def test_a_bad_answer_is_counted_and_its_pair_waits_for_another_try():
    limits = Limits()
    result = plan(limits, client=pretend("this is not JSON"))
    assert result.try_again == [("baby", "school"), ("school", "army")]
    assert limits.spent_today(NOON) == pytest.approx(2 * REAL_COST)


def test_without_an_answer_the_highest_cost_is_counted_because_the_real_one_is_not_known():
    limits = Limits()
    result = plan(limits, client=pretend(status="silent"))
    assert result.plans == {}
    assert len(result.try_again) == 2
    assert limits.spent_today(NOON) >= ONE_REQUEST
