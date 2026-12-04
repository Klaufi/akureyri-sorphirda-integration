"""Pure date functions; date windows are inclusive in source data."""
from datetime import date, timedelta
from pathlib import Path
import json


def load_data():
    return json.loads(Path(__file__).with_name("schedule.json").read_text(encoding="utf-8"))


def municipality_data(data, settings):
    municipality = settings.get("municipality", "akureyri")
    if municipality == "akureyri":
        return data, settings

    # A neighborhood does not imply a collection route. Only explicitly
    # published shared schedules may be used for backend entities or alerts.
    regional = data.get("municipalities", {}).get(municipality, {})
    route = "sameiginlegt"
    return {
        "year": regional.get("year", data["year"]),
        "valid_from": regional.get("valid_from", data["valid_from"]),
        "valid_until": regional.get("valid_until", ""),
        "areas": {group: {route: "Sameiginlegt dagatal"} for group in ("sorp", "endurvinnsla")},
        "schedule": {group: {route: regional.get("schedule", {}).get(group, [])}
                     for group in ("sorp", "endurvinnsla")},
    }, {**settings, "sorp": route, "endurvinnsla": route}


def windows(data, group, zone):
    return [(date.fromisoformat(a), date.fromisoformat(b)) for a, b in data["schedule"][group][zone]]


def next_window(data, group, zone, today):
    return next(((a,b) for a,b in windows(data,group,zone) if b >= today), None)


def covered(data, today):
    return data["valid_from"] <= today.isoformat() <= data["valid_until"]


def active(data, group, zone, today):
    if not covered(data, today):
        return None
    return today.weekday() < 5 and any(a <= today <= b for a,b in windows(data,group,zone))


def starts(data, group, zone, day):
    return [(a,b) for a,b in windows(data,group,zone) if a == day]


def due(data, settings, today, offset):
    day = today + timedelta(days=offset)
    if not covered(data, day):
        return []
    return [(g,a,b) for g in ("sorp","endurvinnsla") for a,b in starts(data,g,settings[g],day)]


def calendar_segments(a,b):
    """Yield contiguous marked days, omitting weekend gaps in source PDF."""
    start = None
    day = a
    while day <= b:
        if day.weekday() < 5:
            if start is None:
                start = day
        elif start is not None:
            yield start, day
            start = None
        day += timedelta(days=1)
    if start is not None:
        yield start, day
