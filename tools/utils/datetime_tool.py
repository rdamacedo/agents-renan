import math
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from langchain_core.tools import tool


@tool
def get_datetime(timezone_name: str = "UTC", offset_days: int = 0) -> str:
    """Returns current date/time in a timezone. Use offset_days for date arithmetic (e.g., 3 = '3 days from now')."""
    try:
        tz = ZoneInfo(timezone_name)
    except (KeyError, Exception):
        return f"**Error**: Unknown timezone `{timezone_name}`. Use IANA names like `America/New_York`."

    now = datetime.now(tz)
    if offset_days:
        now += timedelta(days=offset_days)

    return (
        f"**Date**: {now.strftime('%Y-%m-%d')} ({now.strftime('%A')})\n"
        f"**Time**: {now.strftime('%H:%M:%S')}\n"
        f"**Timezone**: {timezone_name} (UTC{now.strftime('%z')})"
    )
