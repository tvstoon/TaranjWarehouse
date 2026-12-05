from datetime import datetime
import jdatetime


def now_db() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def jalali(value: str | datetime | None, with_time: bool = True) -> str:
    if not value:
        return ""
    dt = datetime.strptime(value, "%Y-%m-%d %H:%M:%S") if isinstance(value, str) else value
    jdt = jdatetime.datetime.fromgregorian(datetime=dt)
    result = jdt.strftime("%Y/%m/%d")
    return f"{result} {dt:%H:%M:%S}" if with_time else result


def parse_jalali(value: str) -> str | None:
    raw = value.strip().replace("-", "/")
    try:
        parts = [int(x) for x in raw.split("/")]
        if len(parts) != 3:
            return None
        dt = jdatetime.date(parts[0], parts[1], parts[2]).togregorian()
        return dt.strftime("%Y-%m-%d")
    except (ValueError, TypeError):
        return None
