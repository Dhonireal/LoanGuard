"""Pure deterministic scoring. No HTTP, logging, storage or network access."""
from data import (
    CHARGE_POINTS,
    KEYWORD_POINTS,
    KNOWN_NAMES,
    PERMISSION_POINTS,
    SAFETY_GUIDE,
)


def check_name(app_name, developer_name):
    combined = f"{app_name} {developer_name}".lower()
    known = any(name.lower() in combined for name in KNOWN_NAMES)
    if known:
        return 0, ["Known bank/NBFC naam match hua (+0); verification nahi hai."]
    return 30, ["Koi known bank/NBFC naam match nahi hua (+30)"]


def check_permissions(permissions):
    selected = set(permissions)
    entries = [(name, points) for name, points in PERMISSION_POINTS.items() if name in selected]
    return sum(points for _, points in entries), [
        f"{name.capitalize()} permission (+{points})" for name, points in entries
    ] or ["Koi listed dangerous permission select nahi hui (+0)"]


def check_keywords(promise_text, description_text):
    text = f"{promise_text} {description_text}".lower()
    matches = [(phrase, points) for phrase, points in KEYWORD_POINTS.items() if phrase in text]
    raw = sum(points for _, points in matches)
    reasons = [f'"{phrase}" keyword (+{points})' for phrase, points in matches]
    if raw > 20:
        reasons.append(f"Keyword category cap adjustment (-{raw - 20}); credited 20/20")
    return min(raw, 20), reasons or ["Koi listed promise keyword match nahi hua (+0)"]


def check_charges(charges_clear):
    points = CHARGE_POINTS[charges_clear]
    labels = {"clear": "Charges clear", "partial": "Charges partially clear",
              "unclear": "Charges unclear", "upfront_fee": "Upfront fee requested"}
    return points, [f"{labels[charges_clear]} (+{points})"]


def check_recovery(recovery_pressure):
    if recovery_pressure:
        return 10, ["Recovery pressure / harassment indicator (+10)"]
    return 0, ["Recovery pressure report nahi hua (+0)"]


def get_verdict(score):
    return "Low Risk" if score <= 30 else "Medium Risk" if score <= 60 else "High Risk"


def analyze(data):
    """Score validated inputs and return the public API response contract."""
    checks = {
        "name_matching": check_name(data["app_name"], data["developer_name"]),
        "permissions": check_permissions(data["permissions"]),
        "keywords": check_keywords(data["promise_text"], data.get("description_text", "")),
        "charges": check_charges(data["charges_clear"]),
        "recovery": check_recovery(data["recovery_pressure"]),
    }
    breakup = {key: value[0] for key, value in checks.items()}
    score = min(sum(breakup.values()), 100)
    return {
        "score": score, "verdict": get_verdict(score), "breakup": breakup,
        "reasons": [reason for _, reasons in checks.values() for reason in reasons],
        "safety_guide": list(SAFETY_GUIDE),
    }
