"""Synthetic wellness analytics and a content-based activity recommender."""

from dataclasses import dataclass
from datetime import date, timedelta
import random

import numpy as np
import pandas as pd


PROFILES = tuple(f"Sample {number:02d}" for number in range(1, 9))
METRICS = ("steps", "sleep_hours", "activity_minutes", "water_liters")
GOALS = ("Movement", "Relaxation", "Routine")
SETTINGS = ("Indoor", "Outdoor", "Either")


def make_records():
    """Create reproducible fictional daily records. No patient data is used."""
    rng = random.Random(42)
    rows = []
    for index, profile in enumerate(PROFILES):
        for day in range(30):
            rows.append({
                "profile": profile,
                "date": date(2026, 1, 1) + timedelta(days=day),
                "steps": max(0, round(4200 + index * 370 + day * 22 + rng.gauss(0, 650))),
                "sleep_hours": round(max(4, min(10, 7.1 + index * 0.08 + rng.gauss(0, 0.55))), 1),
                "activity_minutes": max(0, round(18 + index * 2 + day * 0.15 + rng.gauss(0, 5))),
                "water_liters": round(max(0.5, 1.8 + index * 0.04 + rng.gauss(0, 0.25)), 1),
            })
    return pd.DataFrame(rows)


def profile_window(records, profile, days):
    if profile not in PROFILES or days not in (7, 14, 30):
        raise ValueError("Choose a sample profile and a 7, 14, or 30 day window.")
    return (records[records["profile"] == profile]
            .sort_values("date").tail(days).reset_index(drop=True))


def trend_per_day(frame, metric):
    """Return the least-squares daily change for a selected sample metric."""
    if metric not in METRICS:
        raise ValueError("Unknown metric")
    if len(frame) < 2:
        return 0.0
    x = np.arange(len(frame), dtype=float)
    y = frame[metric].to_numpy(dtype=float)
    return float(np.polyfit(x, y, 1)[0])


@dataclass(frozen=True)
class Activity:
    name: str
    goals: tuple[str, ...]
    setting: str
    minutes: int
    description: str


ACTIVITIES = (
    Activity("Indoor walk", ("Movement",), "Indoor", 10,
             "Walk around a familiar indoor space at a comfortable pace."),
    Activity("Outdoor walk", ("Movement", "Relaxation"), "Outdoor", 20,
             "Take a walk in a familiar outdoor space if it suits you."),
    Activity("Short movement break", ("Movement", "Routine"), "Either", 5,
             "Take a brief movement break during your usual day."),
    Activity("Music break", ("Relaxation",), "Either", 5,
             "Listen to a few minutes of music you enjoy."),
    Activity("Quiet reading", ("Relaxation", "Routine"), "Indoor", 15,
             "Set aside a quiet period to read something you enjoy."),
    Activity("Outdoor observation", ("Relaxation",), "Outdoor", 10,
             "Spend a few minutes noticing your surroundings outdoors."),
    Activity("Plan tomorrow", ("Routine",), "Either", 5,
             "Write a short checklist for tomorrow's daily activities."),
    Activity("Indoor movement session", ("Movement",), "Indoor", 20,
             "Choose a familiar, comfortable indoor movement activity."),
    Activity("Walk and reflect", ("Movement", "Relaxation", "Routine"), "Either", 15,
             "Take a comfortable walk and reflect on your day."),
    Activity("Creative break", ("Relaxation", "Routine"), "Either", 10,
             "Spend a few minutes drawing or writing for enjoyment."),
)


def _vector(goals, setting, minutes):
    goal_values = [2.0 if goal in goals else 0.0 for goal in GOALS]
    place = {"Indoor": (1.0, 0.0), "Outdoor": (0.0, 1.0), "Either": (0.7, 0.7)}[setting]
    return np.array([*goal_values, *place, minutes / 30.0], dtype=float)


def recommend(goal, setting, minutes):
    """Rank feasible activities by cosine similarity to stated preferences."""
    if goal not in GOALS or setting not in SETTINGS or minutes not in (5, 10, 15, 20, 30):
        raise ValueError("Choose a supported goal, setting, and time budget.")
    query = _vector((goal,), setting, minutes)
    results = []
    for activity in ACTIVITIES:
        if activity.minutes > minutes:
            continue
        if setting != "Either" and activity.setting not in (setting, "Either"):
            continue
        vector = _vector(activity.goals, activity.setting, activity.minutes)
        similarity = float(query @ vector / (np.linalg.norm(query) * np.linalg.norm(vector)))
        results.append((activity, similarity))
    return sorted(results, key=lambda item: (-item[1], item[0].name))
