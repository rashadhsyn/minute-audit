"""Audit one continuous UTC session of minute-open timestamps."""
from collections import Counter
from datetime import datetime, timedelta, timezone

STEP = timedelta(minutes=1)


def _utc(value):
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError("Expected a timezone-aware datetime")
    value = value.astimezone(timezone.utc)
    if value.second or value.microsecond:
        raise ValueError("Expected an exact minute")
    return value


def audit(stamps, start, end, width=5):
    """Return defects by window start. End is exclusive, start anchors windows."""
    start, end = _utc(start), _utc(end)
    if type(width) is not int or width <= 0 or start >= end:
        raise ValueError("Expected a positive integer width and start < end")
    counts = Counter()
    for stamp in stamps:
        stamp = _utc(stamp)
        if not start <= stamp < end:
            raise ValueError(f"Outside session: {stamp.isoformat()}")
        counts[stamp] += 1
    result = {}
    cursor = start
    while cursor < end:
        anchor = cursor
        missing, duplicate = [], []
        for _ in range(width):
            if cursor == end:
                break
            if not counts[cursor]:
                missing.append(cursor)
            elif counts[cursor] > 1:
                duplicate.append(cursor)
            cursor += STEP
        partial = (cursor - anchor) // STEP < width
        if missing or duplicate or partial:
            result[anchor] = dict(missing=missing, duplicate=duplicate, partial=partial)
    return result
