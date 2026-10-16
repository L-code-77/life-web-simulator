import random, json, os, sys

if getattr(sys, "frozen", False):
    _base = os.path.join(sys._MEIPASS, "backend")
else:
    _base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_json_path2 = os.path.join(_base, "events_data.json")
if not os.path.isfile(_json_path2):
    _json_path2 = os.path.join(_base, "events_data.json")
_json_path = _json_path2
if not os.path.isfile(_json_path):
    _json_path = os.path.join(os.getcwd(), "events_data.json")
with open(_json_path, "r", encoding="utf-8") as f:
    _data = json.load(f)

CHILDHOOD_EVENTS = _data.get("childhood", [])
SCHOOL_EVENTS = _data.get("school", [])
TEEN_EVENTS = _data.get("teen", [])
COLLEGE_EVENTS = _data.get("college", [])
WORK_EVENTS = _data.get("work", [])
MIDDLE_EVENTS = _data.get("middle", [])
ELDERLY_EVENTS = _data.get("elderly", [])
OLD_EVENTS = _data.get("old", [])

ALL_EVENTS_BY_AGE = {
    "CHILDHOOD_EVENTS": CHILDHOOD_EVENTS,
    "SCHOOL_EVENTS": SCHOOL_EVENTS,
    "TEEN_EVENTS": TEEN_EVENTS,
    "COLLEGE_EVENTS": COLLEGE_EVENTS,
    "WORK_EVENTS": WORK_EVENTS,
    "MIDDLE_EVENTS": MIDDLE_EVENTS,
    "ELDERLY_EVENTS": ELDERLY_EVENTS,
    "OLD_EVENTS": OLD_EVENTS,
}
# ADVENTURE_EVENTS = []  # removed, was empty dead code

def _type_matches(event_type, target_type):
    if target_type is None:
        return True
    if target_type == "major":
        return event_type in ("major", "main")
    return event_type == target_type

def _check_prerequisites(event, completed_events):
    """Check if all prerequisites for an event have been completed"""
    prereqs = event.get("prerequisites", [])
    if not prereqs:
        return True
    return all(p in completed_events for p in prereqs)

def get_random_event(age, luck=50, exclude=None, event_type=None, first_time_only_ids=None, completed_events=None):
    if exclude is None: exclude = set()
    if first_time_only_ids is None: first_time_only_ids = set()
    if completed_events is None: completed_events = set()
    if age <= 2: pool = CHILDHOOD_EVENTS
    elif age <= 6: pool = CHILDHOOD_EVENTS
    elif age <= 12: pool = SCHOOL_EVENTS
    elif age <= 18: pool = TEEN_EVENTS
    elif age <= 22: pool = COLLEGE_EVENTS
    elif age <= 35: pool = WORK_EVENTS
    elif age <= 50: pool = MIDDLE_EVENTS
    elif age <= 65: pool = ELDERLY_EVENTS
    else: pool = OLD_EVENTS

    available = [e for e in pool 
                 if e.get("id") not in (exclude or set())
                 and (not e.get("is_first_time") or e.get("id") not in first_time_only_ids)
                 and e.get("min_age",0) <= age <= e.get("max_age",200) 
                 and _type_matches(e.get("type", "major"), event_type)
                 and _check_prerequisites(e, completed_events)]

    if not available:
        available = [e for e in pool 
                     if e.get("min_age",0) <= age <= e.get("max_age",200) 
                     and _type_matches(e.get("type", "major"), event_type)]

    if not available:
        available = [e for e in pool if e.get("min_age",0) <= age <= e.get("max_age",200)]

    if not available:
        return {"id":"fb","title":"平静的日子","desc":"这段日子没有什么特别的事情发生。","choices":[{"text":"安稳度过","effects":{"快乐":1}}],"min_age":0,"max_age":200,"tags":[],"weight":1}

    # Age-stratified weighting: young more positive, old more negative
    weights = []
    for e in available:
        w = e.get("weight", 5)
        has_neg = False
        for ch in e.get("choices", []):
            for v in ch.get("effects", {}).values():
                if isinstance(v, (int, float)) and v < 0:
                    has_neg = True
                    break
            if has_neg:
                break
        if age < 18:
            w = w * (0.5 if has_neg else 1.5)
        elif age >= 50:
            w = w * (1.5 if has_neg else 0.7)
        else:
            w = w * (0.9 if has_neg else 1.1)
        weights.append(max(0.1, w))
    return random.choices(available, weights=weights, k=1)[0]

HIDDEN_EVENTS = _data.get('hidden', [])

