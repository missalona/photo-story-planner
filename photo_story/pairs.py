"""Which photos stand next to each other, and which pairs still need a plan.

A plan belongs to two photos and not to a place in the album. `plans` is a dictionary: (first photo, second photo) -> plan.
"""


def pairs(photos):
    """Return every two neighbouring photos, in the order of the album."""
    return list(zip(photos, photos[1:]))


def ready(photos, plans):
    """Return the plans that fit the album as it is now."""
    return {pair: plans[pair] for pair in pairs(photos) if pair in plans}


def waiting(photos, plans):
    """Return the pairs that have no plan yet."""
    return [pair for pair in pairs(photos) if pair not in plans]
