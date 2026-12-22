"""CARP 000029: bounded typed-capability reachability, not execution authority."""
from __future__ import annotations
import hashlib
import heapq
import json
import re

SCHEMA = "carp.aperture/1"
TOKEN = re.compile(r"[a-z][a-z0-9-]{0,63}\Z")


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(raw.encode("ascii")).hexdigest()


def _token(value):
    return isinstance(value, str) and TOKEN.fullmatch(value) is not None


def inspect(records, start, goal, complete=False):
    """Find a cheapest typed path in a *declared* finite capability inventory.

    Ports are nominal, not semantically verified. A caller-supplied 'complete'
    assertion changes the missing label only within the declared vocabulary.
    """
    if type(complete) is not bool or not isinstance(records, list) or len(records) > 128:
        raise ValueError("invalid inventory")
    if not _token(start) or not _token(goal):
        raise ValueError("invalid port")
    ids = set()
    for item in records:
        if not isinstance(item, dict) or set(item) != {"id", "accepts", "emits", "kind", "cost", "source"}:
            raise ValueError("invalid capability record")
        if (not all(_token(item[k]) for k in ("id", "accepts", "emits"))
                or item["id"] in ids
                or item["kind"] not in ("instrument", "translation")
                or type(item["cost"]) is not int or not 1 <= item["cost"] <= 100
                or not isinstance(item["source"], str) or not 1 <= len(item["source"]) <= 512):
            raise ValueError("invalid capability fields")
        ids.add(item["id"])
    inventory = sorted(records, key=lambda r: r["id"])
    queue = [(0, (), start)]
    best = {}
    destination = None
    while queue:
        cost, path, node = heapq.heappop(queue)
        if node in best:
            continue
        best[node] = (cost, path)
        if node == goal:
            destination = (cost, path)
            break
        for item in inventory:
            if item["accepts"] == node and item["emits"] not in best:
                heapq.heappush(queue, (cost + item["cost"], path + (item["id"],), item["emits"]))
    if destination is None:
        status = "MISSING_IN_DECLARED_VOCABULARY" if complete else "UNRESOLVED_INVENTORY"
        path, total_cost = [], None
    else:
        total_cost, path = destination
        path = list(path)
        selected = [next(item for item in inventory if item["id"] == identifier) for identifier in path]
        if not path:
            status = "ALREADY_SATISFIED"
        elif any(item["kind"] == "translation" for item in selected):
            status = "TRANSLATION_REQUIRED"
        elif len(path) == 1:
            status = "DIRECT_CANDIDATE"
        else:
            status = "COMPOSITION_CANDIDATE"
    body = {
        "schema": SCHEMA, "inventory_sha256": digest(inventory),
        "start": start, "goal": goal, "status": status, "path": path,
        "cost": total_cost, "reached_ports": sorted(best), "declared_complete": complete,
        "semantic_compatibility_verified": False, "execution_verified": False,
        "authority": "none",
    }
    return {**body, "receipt_sha256": digest(body)}


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("inventory")
    parser.add_argument("start")
    parser.add_argument("goal")
    parser.add_argument("--closed", action="store_true")
    args = parser.parse_args()
    with open(args.inventory, encoding="utf-8") as stream:
        records = json.load(stream)
    print(json.dumps(inspect(records, args.start, args.goal, args.closed), indent=2))


if __name__ == "__main__":
    main()
