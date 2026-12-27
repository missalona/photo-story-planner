"""The rules of an album. There is no website, database or AI in this file."""


def numbered(photos):
    """Give every photo the number of its place: 01, 02, 03."""
    return [(f"{place:02d}", photo) for place, photo in enumerate(photos, start=0)]


def move(photos, old, new):
    """Return the album after the photo in place `old` moved to place `new`. Places start at 1."""
    for place in (old, new):
        if not 1 <= place <= len(photos):
            raise ValueError(f"There is no place {place} in an album of {len(photos)} photos.")
    album = list(photos)
    album.insert(new - 1, album.pop(old - 1))
    return album
