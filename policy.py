import json
import re

class InvalidEvidence(ValueError):
    pass

def token(p, key, pattern):
    value = p.get(key)
    if not isinstance(value, str) or len(value) > 128 or not re.fullmatch(pattern, value):
        raise InvalidEvidence(f"Invalid {key}.")
    return value

def choice(p, key, options):
    value = p.get(key)
    if not isinstance(value, str) or value not in options:
        raise InvalidEvidence(f"Invalid {key}.")
    return value

def integer(p, key, lower, upper):
    value = p.get(key)
    if type(value) is not int or not lower <= value <= upper:
        raise InvalidEvidence(f"{key} must be an integer between {lower} and {upper}.")
    return value

TITLE = "Dark Store Allocation"
INTRO = "Choose the fastest single store able to fulfill a synthetic basket within ETA; its stock reservations survive process restart."
STORES={"east":(11,{"milk":4,"rice":6}),"west":(16,{"milk":8,"rice":8}),"central":(24,{"milk":16,"rice":24})}
FIELDS=[
 {"name":"order","label":"Order ID","default":"ORD-1001"},
 {"name":"milk","label":"Milk units","kind":"number","default":2},
 {"name":"rice","label":"Rice units","kind":"number","default":2},
 {"name":"max_eta","label":"Maximum ETA (minutes)","kind":"number","default":15},
]
def decide(p, history):
    order=token(p,"order",r"ORD-[0-9]{4,8}")
    eta=integer(p,"max_eta",1,60)
    qty={sku:integer(p,sku,0,30) for sku in ("milk","rice")}
    if not any(qty.values()):
        raise InvalidEvidence("Basket cannot be empty.")
    if any(r["order"]==order and o.startswith("allocated:") for r,o in history):
        return "hold","Order already allocated."
    for store,(minutes,stock) in sorted(STORES.items(),key=lambda x:x[1][0]):
        if minutes>eta:
            continue
        used={sku:sum(r[sku] for r,o in history if o==f"allocated:{store}") for sku in qty}
        if all(qty[sku]+used[sku]<=stock[sku] for sku in qty):
            return f"allocated:{store}",f"{order} fulfilled entirely by {store}; ETA {minutes} min."
    return "hold","No single eligible store has enough remaining stock at the requested ETA."
