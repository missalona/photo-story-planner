from photo_story.album import move
from photo_story.pairs import pairs, ready, waiting

FIVE = ["baby", "school", "army", "wedding", "home"]


def test_5_photos_give_4_pairs_in_the_right_order():
    assert pairs(FIVE) == [("baby", "school"), ("school", "army"), ("army", "wedding"), ("wedding", "home")]


def test_the_largest_album_of_40_photos_gives_39_pairs():
    assert len(pairs(list(range(40)))) == 39


def test_moving_one_photo_keeps_the_plans_of_the_pairs_that_did_not_change():
    plans = {pair: f"plan for {pair[0]} and {pair[1]}" for pair in pairs(FIVE)}
    album = move(FIVE, old=5, new=1)
    assert ready(album, plans) == {
        ("baby", "school"): "plan for baby and school",
        ("school", "army"): "plan for school and army",
        ("army", "wedding"): "plan for army and wedding",
    }
    assert waiting(album, plans) == [("home", "baby")]


def test_the_same_two_photos_in_the_other_order_need_a_new_plan():
    plans = {("baby", "school"): "from baby to school"}
    assert ready(["school", "baby"], plans) == {}
    assert waiting(["school", "baby"], plans) == [("school", "baby")]


def test_moving_a_photo_and_moving_it_back_needs_no_new_plan():
    plans = {pair: "plan" for pair in pairs(FIVE)}
    moved = move(FIVE, old=2, new=4)
    assert waiting(moved, plans) != []
    assert waiting(move(moved, old=4, new=2), plans) == []
