# Minute Audit

Check minute-open timestamps before aggregating data. Five records can hide a missing minute if another timestamp appears twice. This offline Python module reports both defects without filling gaps or discarding rows silently.

## Example

Run from this directory with Python 3.10+ and no dependencies.

```python
from datetime import datetime, timezone
from minute_audit import audit, STEP

start = datetime(2026, 1, 5, 14, 30, tzinfo=timezone.utc)
rows = [start + n * STEP for n in (0, 1, 1, 3, 4)]
issues = audit(rows, start, start + 5 * STEP)
assert issues[start]["missing"] == [start + 2 * STEP]
assert issues[start]["duplicate"] == [start + STEP]
```

Windows start at the supplied start time. End is exclusive. Set width to 5, 15 or 60 for common intervals. Each affected window lists missing minutes, repeated minutes once each, and whether the final window is shorter than requested. All returned times are UTC. An empty dictionary means every expected minute appeared exactly once and all windows were full.

Use one continuous session per call. Split scheduled breaks first. Input order is ignored. Naive, off-minute and out-of-range timestamps raise ValueError. This checks timestamp coverage only. It cannot validate prices, volume or exchange calendars.

## Tests and contributions

Run `python -m unittest -v`. Include a minimal synthetic regression test for any proposed fix. Keep account details and licensed market feeds out of examples and issues.
