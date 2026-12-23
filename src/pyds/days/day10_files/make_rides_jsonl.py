"""Day 10 data generator. Writes data/rides.jsonl next to this script.

Provided course material, not graded work: copy it into your Day 10 folder and run
    uv run python make_rides_jsonl.py
It prints a manifest of the defects it injected. Your converter's reject count must
equal the manifest's total.
"""

import json
import random
from collections import Counter
from pathlib import Path

N_LINES = 20_000
DEFECT_RATE = 0.05
BLANK_RATE = 0.002
SEED = 10

CITIES = ["Boston", "Cambridge", "São Paulo", "Zürich", "Washington, D.C.", "Kraków"]
PAYMENTS = ["card", "cash", "app"]
DEFECTS = [
    "malformed_json",
    "not_an_object",
    "missing_field",
    "unknown_field",
    "wrong_type",
    "bool_as_number",
    "out_of_range",
    "non_finite",
    "bad_enum",
    "bad_timestamp",
    "duplicate_id",
]
REQUIRED = ["ride_id", "started_at", "city", "distance_km", "fare", "payment", "rating"]


def valid_ride(rng: random.Random, ride_id: int) -> dict[str, object]:
    distance = round(rng.lognormvariate(1.2, 0.7), 2)
    fare: float = round(2.5 + 1.8 * distance, 2)
    if rng.random() < 0.05:
        fare = round(fare)  # an int: JSON writes 12, not 12.0. Still a valid fare
    return {
        "ride_id": ride_id,
        "started_at": f"2026-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}"
        f"T{rng.randint(0, 23):02d}:{rng.randint(0, 59):02d}:00",
        "city": rng.choice(CITIES),
        "distance_km": distance,
        "fare": fare,
        "payment": rng.choice(PAYMENTS),
        "rating": rng.choice([1, 2, 3, 4, 5, 5, 5, None]),
    }


def corrupt(
    rng: random.Random, ride: dict[str, object], kind: str, used_ids: list[int]
) -> str:
    if kind == "malformed_json":
        text = json.dumps(ride)
        return text[: rng.randint(1, len(text) - 1)]
    if kind == "not_an_object":
        return json.dumps(list(ride.values()))
    if kind == "missing_field":
        del ride[rng.choice(REQUIRED)]
    elif kind == "unknown_field":
        ride["tip"] = 2.0
    elif kind == "wrong_type":
        ride["distance_km"] = str(ride["distance_km"])
    elif kind == "bool_as_number":
        ride["rating"] = True
    elif kind == "out_of_range":
        field, value = rng.choice(
            [("fare", -4.5), ("distance_km", -1.0), ("rating", 7)]
        )
        ride[field] = value
    elif kind == "non_finite":
        ride[rng.choice(["fare", "distance_km"])] = rng.choice(
            [float("nan"), float("inf")]
        )
    elif kind == "bad_enum":
        ride["payment"] = "crypto"
    elif kind == "bad_timestamp":
        ride["started_at"] = "2026-02-30T08:15:00"
    elif kind == "duplicate_id":
        ride["ride_id"] = rng.choice(used_ids)
    return json.dumps(ride, ensure_ascii=False)


def main() -> None:
    rng = random.Random(SEED)
    out = Path(__file__).parent / "data" / "rides.jsonl"
    out.parent.mkdir(exist_ok=True)
    manifest: Counter[str] = Counter()
    used_ids: list[int] = []
    next_id = 100_001
    with out.open("w", encoding="utf-8", newline="\n") as f:
        for _ in range(N_LINES):
            if rng.random() < BLANK_RATE:
                f.write("\n")
                manifest["blank_line (skip, not a reject)"] += 1
                continue
            ride = valid_ride(rng, next_id)
            next_id += 1
            if used_ids and rng.random() < DEFECT_RATE:
                kind = rng.choice(DEFECTS)
                f.write(corrupt(rng, ride, kind, used_ids) + "\n")
                manifest[kind] += 1
            else:
                used_ids.append(next_id - 1)
                f.write(json.dumps(ride, ensure_ascii=False) + "\n")
                manifest["valid"] += 1
    rejects = sum(n for k, n in manifest.items() if k in DEFECTS)
    for kind, n in sorted(manifest.items()):
        print(f"{kind:32} {n:6,}")
    print(f"{'TOTAL REJECTS EXPECTED':32} {rejects:6,}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
