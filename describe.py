import json
def describe(e):
    """Turns an event row into a plain sentence a person would write."""
    p, t = json.loads(e["payload"]), e["type"]
    if t == "work_item.created": return f"created work item {p['code']} ({p['title']})"
    if t == "evidence.submitted":
        target = f"work item #{p['work_item_id']}" if p.get("work_item_id") else f"change order #{p['change_id']}"
        return f"uploaded photo evidence #{e['entity_id']} (taken {p['taken_at'].replace('T', ' ')}) for {target}"
    if t == "change.submitted": return f"submitted change order #{e['entity_id']}: {p['title']} (cost impact {p['cost_impact']:,.2f})"
    if t == "change.decision":
        c = f" with the comment “{p['comment']}”" if p["comment"] else ""
        return f"{p['decision']} change order #{e['entity_id']} as {p['role']}{c}"
    return t
