import pytz
from datetime import datetime, timezone


def get_user_local_time(tz_name: str) -> datetime:
    """Get current time in user's timezone."""
    tz = pytz.timezone(tz_name)
    return datetime.now(tz)


def get_local_hour(tz_name: str) -> int:
    """Get current hour in user's timezone (0-23)."""
    return get_user_local_time(tz_name).hour


def guess_timezone_from_offset(offset_hours: int) -> str:
    """Best-guess timezone name from UTC offset."""
    offset_map = {
        -12: "Etc/GMT+12",
        -11: "Pacific/Midway",
        -10: "Pacific/Honolulu",
        -9: "America/Anchorage",
        -8: "America/Los_Angeles",
        -7: "America/Denver",
        -6: "America/Chicago",
        -5: "America/New_York",
        -4: "America/Santiago",
        -3: "America/Sao_Paulo",
        -2: "Atlantic/South_Georgia",
        -1: "Atlantic/Azores",
        0: "Europe/London",
        1: "Europe/Berlin",
        2: "Europe/Kyiv",
        3: "Europe/Moscow",
        4: "Asia/Dubai",
        5: "Asia/Karachi",
        5.5: "Asia/Kolkata",
        6: "Asia/Dhaka",
        7: "Asia/Bangkok",
        8: "Asia/Shanghai",
        9: "Asia/Tokyo",
        10: "Australia/Sydney",
        11: "Pacific/Noumea",
        12: "Pacific/Auckland",
    }
    return offset_map.get(offset_hours, "UTC")


def timezone_overlap_hours(tz1: str, tz2: str) -> float:
    """Calculate how many working hours (9-21) overlap between two timezones."""
    h1 = get_local_hour(tz1)
    h2 = get_local_hour(tz2)
    # Hour difference
    diff = abs(h1 - h2)
    if diff > 12:
        diff = 24 - diff
    # Working hours overlap: if both are in 9-21 range, they overlap
    # Simplified: overlap is inversely proportional to hour difference
    if diff <= 3:
        return 1.0
    elif diff <= 6:
        return 0.5
    else:
        return 0.2


def get_active_time_hour_ranges(active_time: str) -> list[tuple[int, int]]:
    """Map active_time enum to hour ranges."""
    ranges = {
        "morning": [(6, 12)],
        "daytime": [(10, 18)],
        "evening": [(17, 23)],
        "night": [(22, 6)],
    }
    return ranges.get(active_time, [(9, 21)])


def is_currently_active(tz_name: str, active_time: str | None) -> bool:
    """Check if user is likely active right now based on their timezone and preferred time."""
    if not active_time:
        return True  # Unknown = always potentially active
    local_hour = get_local_hour(tz_name)
    ranges = get_active_time_hour_ranges(active_time)
    for start, end in ranges:
        if start <= end:
            if start <= local_hour < end:
                return True
        else:  # Night: wraps around midnight
            if local_hour >= start or local_hour < end:
                return True
    return False
