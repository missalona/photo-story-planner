import pytest

from photo_story.album import move, numbered


def test_three_photos_get_the_numbers_01_02_03():
    assert numbered(["baby", "school", "wedding"]) == [("01", "baby"), ("02", "school"), ("03", "wedding")]


def test_moving_the_last_photo_to_the_first_place_changes_the_others():
    album = move(["baby", "school", "wedding"], old=3, new=1)
    assert numbered(album) == [("01", "wedding"), ("02", "baby"), ("03", "school")]


def test_no_number_is_missing_or_used_twice_after_any_move():
    photos = [f"photo {n}" for n in range(1, 13)]
    for old in range(1, 13):
        for new in range(1, 13):
            album = move(photos, old, new)
            assert [number for number, _ in numbered(album)] == ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"]
            assert sorted(album) == sorted(photos)
            assert album[new - 1] == photos[old - 1]


@pytest.mark.parametrize("old, new", [(0, 1), (4, 1), (1, 0), (1, 4)])
def test_a_place_that_does_not_exist_is_refused(old, new):
    with pytest.raises(ValueError):
        move(["baby", "school", "wedding"], old, new)
