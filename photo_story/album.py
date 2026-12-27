"""The rules of an album. There is no website, database or AI in this file."""

MIN_PHOTOS = 2
MAX_PHOTOS = 40
MAX_PHOTO_BYTES = 50 * 1024 * 1024


class Refused(ValueError):
    """A rule says no. The message is written for the person who uses the page."""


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
    _check_place(photos, old)
    _check_place(photos, new)
    album = list(photos)
    album.insert(new - 1, album.pop(old - 1))
    return album


def remove(photos, place):
    """Return the album without the photo in place `place`. Places start at 1."""
    _check_place(photos, place)
    return [*photos[:place - 1], *photos[place:]]


def _check_place(photos, place):
    if not 1 <= place <= len(photos):
        raise ValueError(f"There is no place {place} in an album of {len(photos)} photos.")


class Album:
    """The album of one client. It is open until it is sent, and then it is locked."""

    def __init__(self, limit=MAX_PHOTOS):
        self.limit = limit
        self.photos = []
        self.sent = False

    def add(self, photo, size):
        self._must_be_open()
        self.photos = add(self.photos, photo, size, self.limit)

    def move(self, old, new):
        self._must_be_open()
        self.photos = move(self.photos, old, new)

    def remove(self, place):
        self._must_be_open()
        self.photos = remove(self.photos, place)

    def send(self):
        """Lock the album. True the first time, False when it was already sent."""
        if self.sent:
            return False
        if len(self.photos) < MIN_PHOTOS:
            raise Refused(f"An album needs at least {MIN_PHOTOS} photos. Please add another one and send it again.")
        self.sent = True
        return True

    def _must_be_open(self):
        if self.sent:
            raise Refused("This album was already sent, so it cannot be changed.")
