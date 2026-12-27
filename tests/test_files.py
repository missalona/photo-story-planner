import pytest

from photo_story.album import Refused
from photo_story.files import photo_kind

REST = b"\x00" * 40


@pytest.mark.parametrize("start, kind", [
    (b"\xff\xd8\xff\xe0", "jpg"),
    (b"\x89PNG\r\n\x1a\n", "png"),
    (b"RIFF\x24\x00\x00\x00WEBP", "webp"),
    (b"\x00\x00\x00\x18ftypheic", "heic"),
    (b"\x00\x00\x00\x18ftypmif1", "heic"),
])
def test_photos_are_recognised_by_their_first_bytes(start, kind):
    assert photo_kind(start + REST) == kind


def test_a_pdf_that_was_renamed_to_photo_jpg_is_refused(tmp_path):
    file = tmp_path / "photo.jpg"
    file.write_bytes(b"%PDF-1.7\n" + REST)
    with pytest.raises(Refused, match="not a photo"):
        photo_kind(file.read_bytes())


@pytest.mark.parametrize("start", [
    b"RIFF\x24\x00\x00\x00WAVE",
    b"\x00\x00\x00\x18ftypisom",
    b"<svg onload=1>",
    b"",
], ids=["sound", "video", "svg", "empty"])
def test_other_files_are_refused_also_when_they_start_like_a_photo(start):
    with pytest.raises(Refused):
        photo_kind(start)
