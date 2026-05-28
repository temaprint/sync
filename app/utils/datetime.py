from datetime import datetime, timezone


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def format_relative(dt: datetime) -> str:
    """Format datetime as relative time string (e.g., '5 мин назад')."""
    now = datetime.now(timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)

    diff = now - dt
    seconds = int(diff.total_seconds())

    if seconds < 60:
        return "только что"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes} мин назад"
    elif seconds < 86400:
        hours = seconds // 3600
        return f"{hours}ч назад"
    else:
        days = seconds // 86400
        return f"{days}д назад"
