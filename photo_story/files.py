"""What kind of file is it? The answer comes from the content, because a name can be wrong."""

from .album import Refused

HEIC_BRANDS = {b"heic", b"heix", b"heim", b"heis", b"hevc", b"hevx", b"mif1", b"msf1"}


def photo_kind(data):
    """Return jpg, png, webp or heic. `data` is the start of the file, at least 12 bytes."""
    if data.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    if data[4:8] == b"ftyp" and data[8:12] in HEIC_BRANDS:
        return "heic"
    raise Refused("This file is not a photo that we can open. Please choose a JPG, PNG, WEBP or HEIC photo.")
