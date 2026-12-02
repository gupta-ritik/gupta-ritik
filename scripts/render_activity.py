"""Render a 30-day GitHub activity SVG from contribution-day JSON lines."""

import json
import sys
from datetime import date, datetime, timedelta, timezone

LEFT, RIGHT = 54, 692
TOP, BOTTOM = 70, 184
WINDOW = 30


def render_activity(contributions: dict[date, int], end: date) -> str:
    days = [end - timedelta(days=offset) for offset in reversed(range(WINDOW))]
    counts = [contributions[day] for day in days]
    maximum = max(counts)
    scale = max(maximum, 1)
    points = [
        (LEFT + index * (RIGHT - LEFT) / (WINDOW - 1),
         BOTTOM - count * (BOTTOM - TOP) / scale)
        for index, count in enumerate(counts)
    ]
    coordinates = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    markers = "\n".join(
        f'    <circle cx="{x:.2f}" cy="{y:.2f}" r="3"><title>'
        f'{day.isoformat()} — {count}</title></circle>'
        for (x, y), day, count in zip(points, days, counts, strict=True)
    )
    label = f"{sum(counts)} contributions over 30 calendar days, ending {end.isoformat()}."
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="720" height="226" viewBox="0 0 720 226" role="img" aria-labelledby="title summary">
  <title id="title">30-day GitHub activity</title>
  <desc id="summary">{label}</desc>
  <rect x="1" y="1" width="718" height="224" rx="16" fill="#090d14" stroke="#29394d" stroke-width="2"/>
  <path d="M54 70H692M54 127H692M54 184H692" stroke="#29394d"/>
  <polygon points="{LEFT},{BOTTOM} {coordinates} {RIGHT},{BOTTOM}" fill="#14382f"/>
  <polyline points="{coordinates}" fill="none" stroke="#62eea4" stroke-width="3" stroke-linejoin="round"/>
  <g fill="#77baff">
{markers}
  </g>
  <g font-family="ui-monospace, Consolas, monospace" font-size="17" fill="#a8bbd1">
    <text x="28" y="38" font-size="22" fill="#77baff">30-day activity</text>
    <text x="692" y="38" text-anchor="end">{sum(counts)} contributions</text>
    <text x="42" y="76" text-anchor="end">{scale}</text>
    <text x="42" y="190" text-anchor="end">0</text>
    <text x="54" y="211">{days[0].isoformat()}</text>
    <text x="692" y="211" text-anchor="end">{end.isoformat()}</text>
  </g>
</svg>"""


def main() -> None:
    contributions: dict[date, int] = {}
    today = datetime.now(timezone.utc).date()
    for line in sys.stdin:
        record = json.loads(line)
        day = date.fromisoformat(record["date"])
        if day <= today:
            contributions[day] = int(record["contributionCount"])
    if not contributions:
        raise ValueError("GitHub returned no contribution days")
    print(render_activity(contributions, max(contributions)))


if __name__ == "__main__":
    main()
