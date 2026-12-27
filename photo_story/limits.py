"""The daily limits of the planner: money for the model, and plans for one album.

The counts are kept in memory for now. With the website (v3) they move to the database, so a restart does not lose them.
"""

from zoneinfo import ZoneInfo

from .album import Refused

DOLLARS_A_DAY = 1
PLANS_A_DAY = 3
HOME = ZoneInfo("Asia/Jerusalem")


def _day(now):
    """The date in Israel. `now` must have a time zone."""
    return now.astimezone(HOME).date()


class Limits:
    def __init__(self):
        self._dollars = {}  # (day, album) -> dollars
        self._plans = {}  # (day, album) -> number of plans

    def spent_today(self, now):
        return sum(dollars for (day, _), dollars in self._dollars.items() if day == _day(now))

    def plans_today(self, album, now):
        return self._plans.get((_day(now), album), 0)

    def start_plan(self, album, now):
        """Count one more plan for this album, or refuse."""
        if self.plans_today(album, now) >= PLANS_A_DAY:
            raise Refused(f"This album was already planned {PLANS_A_DAY} times today. You can plan it again tomorrow.")
        self._plans[_day(now), album] = self.plans_today(album, now) + 1

    def reserve(self, album, dollars, now):
        """Put aside the highest cost of a request before it is sent, or refuse."""
        if self.spent_today(now) + dollars > DOLLARS_A_DAY:
            raise Refused(f"The planner reached its limit of ${DOLLARS_A_DAY} for today. It works again tomorrow.")
        self._dollars[_day(now), album] = self._dollars.get((_day(now), album), 0) + dollars

    def settle(self, album, reserved, real, now):
        """Replace the highest cost with the real one."""
        self._dollars[_day(now), album] += real - reserved
