"""The rules of an album. There is no website, database or AI in this file."""

MAX_PHOTOS = 40
MAX_PHOTO_BYTES = 50 * 1024 * 1024


class Refused(ValueError):
    """A rule of the album says no. The message is written for the client."""


def add(photos, photo, size, limit=MAX_PHOTOS):
    """Return the album with one more photo at the end. `size` is in bytes."""
    if len(photos) >= limit:
        raise Refused(f"Your album holds {limit} photos, and it is full. To add this photo, first remove another one.")
    if size > MAX_PHOTO_BYTES:
        raise Refused("This photo is larger than 50 MB. Please choose a smaller copy.")
    return [*photos, photo]


def numbered(photos):
    """Give every photo the number of its place: 01, 02, 03."""
    return [(f"{place:02d}", photo) for place, photo in enumerate(photos, start=1)]


def move(photos, old, new):
    """Return the album after the photo in place `old` moved to place `new`. Places start at 1."""
    for place in (old, new):
        if not 1 <= place <= len(photos):
            raise ValueError(f"There is no place {place} in an album of {len(photos)} photos.")
    album = list(photos)
    album.insert(new - 1, album.pop(old - 1))
    return album
