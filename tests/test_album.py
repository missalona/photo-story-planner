import pytest

from photo_story.album import MAX_PHOTO_BYTES, Album, Refused, add, move, numbered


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


def test_an_album_for_30_photos_refuses_number_31_and_says_why():
    album = []
    for n in range(1, 31):
        album = add(album, f"photo {n}", size=1000, limit=30)
    before = list(album)
    with pytest.raises(Refused, match="holds 30 photos"):
        add(album, "photo 31", size=1000, limit=30)
    assert album == before


def test_a_photo_larger_than_50_mb_is_refused_and_says_why():
    album = ["baby"]
    with pytest.raises(Refused, match="larger than 50 MB"):
        add(album, "huge", size=50 * 1024 * 1024 + 1, limit=30)
    assert album == ["baby"]


def test_a_photo_of_exactly_50_mb_is_accepted():
    assert add(["baby"], "large", size=MAX_PHOTO_BYTES, limit=30) == ["baby", "large"]


def test_an_album_without_a_limit_of_its_own_holds_40_photos():
    album = [f"photo {n}" for n in range(1, 40)]
    album = add(album, "photo 40", size=1000)
    with pytest.raises(Refused, match="holds 40 photos"):
        add(album, "photo 41", size=1000)


def test_adding_gives_a_new_album_and_does_not_change_the_old_one():
    old = ["baby"]
    assert add(old, "school", size=1000) == ["baby", "school"]
    assert old == ["baby"]


def album_with(*photos):
    album = Album(limit=30)
    for photo in photos:
        album.add(photo, size=1000)
    return album


def test_pressing_send_twice_sends_the_album_once():
    album = album_with("baby", "school")
    assert album.send() is True
    assert album.send() is False
    assert album.sent
    assert album.photos == ["baby", "school"]


@pytest.mark.parametrize("change", [
    lambda album: album.add("wedding", size=1000),
    lambda album: album.move(2, 1),
    lambda album: album.remove(1),
], ids=["add", "move", "remove"])
def test_an_album_can_be_changed_before_sending_and_not_after(change):
    open_album = album_with("baby", "school")
    change(open_album)
    assert open_album.photos != ["baby", "school"]

    sent_album = album_with("baby", "school")
    sent_album.send()
    with pytest.raises(Refused, match="already sent"):
        change(sent_album)
    assert sent_album.photos == ["baby", "school"]


@pytest.mark.parametrize("photos", [[], ["baby"]], ids=["empty", "one photo"])
def test_an_album_with_fewer_than_2_photos_is_not_sent_and_stays_open(photos):
    album = album_with(*photos)
    with pytest.raises(Refused, match="at least 2 photos"):
        album.send()
    assert not album.sent
    album.add("school", size=1000)
    assert album.photos == [*photos, "school"]


def test_removing_a_photo_closes_the_gap_in_the_numbers():
    album = album_with("baby", "school", "wedding")
    album.remove(2)
    assert numbered(album.photos) == [("01", "baby"), ("02", "wedding")]


@pytest.mark.parametrize("place", [0, 3])
def test_removing_from_a_place_that_does_not_exist_is_refused(place):
    album = album_with("baby", "school")
    with pytest.raises(ValueError):
        album.remove(place)
    assert album.photos == ["baby", "school"]
