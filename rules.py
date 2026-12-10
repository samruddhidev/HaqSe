"""Deterministic eligibility engine. The LLM never decides eligibility."""
import json
from pathlib import Path

SCHEMES = json.loads(Path(__file__).with_name("schemes.json").read_text(encoding="utf-8"))
UNKNOWN = "unknown"  # user said "don't know": stop asking, treat as unconfirmed

# field -> (allowed values, what to find out). Order = order questions are asked in.
FIELDS = {
    "age": ("number", "their age in years"),
    "gender": ("'F', 'M' or 'O' (other)", "whether they are a woman, a man, or other"),
    "marital_status": ("'unmarried', 'married', 'widowed' or 'divorced_separated'",
                       "whether they are unmarried, married, widowed, or divorced/separated"),
    "is_farmer": ("true/false", "whether they do farming"),
    "owns_farmland": ("true/false", "whether the farmland is in their or their family's name"),
    "unorganised_worker": ("true/false", "whether they do daily-wage, labour, domestic or other informal work without a salaried job"),
    "annual_income": ("number", "the total yearly income of their whole household in rupees"),
    "is_bpl": ("true/false", "whether the family has a BPL / yellow / Antyodaya ration card"),
    "is_disabled": ("true/false", "whether they have a physical or mental disability"),
    "is_pregnant": ("true/false", "whether they are currently pregnant"),
    "has_lpg": ("true/false", "whether the household already has an LPG gas connection"),
    "income_tax_payer": ("true/false", "whether anyone in the family pays income tax"),
    "govt_employee": ("true/false", "whether they have a government job or government pension"),
    "epfo_esic_member": ("true/false", "whether they get PF or ESIC from an employer"),
}

OPS = {
    "eq": lambda a, b: a == b,
    "in": lambda a, b: a in b,
    "gte": lambda a, b: a >= b,
    "lte": lambda a, b: a <= b,
}


def eval_rule(profile, rule):
    """True / False, or None if not known (yet)."""
    if "any" in rule:
        res = [eval_rule(profile, r) for r in rule["any"]]
        if True in res:
            return True
        return None if None in res else False
    if "all" in rule:
        res = [eval_rule(profile, r) for r in rule["all"]]
        if False in res:
            return False
        return None if None in res else True
    val = profile.get(rule["field"])
    if val is None or val == UNKNOWN:
        return None
    try:
        return OPS[rule["op"]](val, rule["value"])
    except TypeError:
        return None


def _unasked_fields(profile, rule):
    for key in ("any", "all"):
        if key in rule:
            if eval_rule(profile, rule) is not None:
                return set()
            return set().union(*(_unasked_fields(profile, r) for r in rule[key]))
    return {rule["field"]} if rule["field"] not in profile else set()


def match(profile):
    """Schemes not ruled out: 'eligible' (all rules pass) or 'maybe' (something unconfirmed)."""
    out = []
    for s in SCHEMES:
        res = [eval_rule(profile, r) for r in s["rules"]]
        if False in res:
            continue
        out.append({**s, "status": "eligible" if None not in res else "maybe"})
    return out


def next_missing_field(profile):
    """Next question worth asking: only fields that can still change some result."""
    needed = set()
    for s in match(profile):
        for r in s["rules"]:
            needed |= _unasked_fields(profile, r)
    return next((f for f in FIELDS if f in needed), None)
