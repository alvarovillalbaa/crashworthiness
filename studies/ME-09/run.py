"""Reproducible computational pilot. Only --capture writes, once."""
import argparse
import hashlib
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encode(data):
    return json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    protocol = ROOT / "protocol.json"
    spec = json.loads(protocol.read_bytes())
    inputs = {path.name: digest(path) for path in ROOT.glob("ME-*.json")}
    require(inputs == spec.get("inputs_sha256", {}), "exchange fixture mismatch")
    result = {
        "id": spec["id"], "version": spec["version"], "evidence": spec["evidence"],
        "protocol_sha256": digest(protocol), "code_sha256": digest(Path(__file__)),
        "inputs_sha256": inputs, **experiment(),
    }
    output = ROOT / "result.json"
    data = encode(result)
    if args.capture:
        with output.open("x", encoding="utf-8") as file:
            file.write(data)
    else:
        require(output.read_bytes() == data.encode(), "result mismatch")
    print(encode(result["summary"]), end="")


LENGTH = 0.1


def impact(split, case):
    strength, angle, error, energy = case
    # Thickness ratio sum stays at two, including transfer error.
    ratios = (split + error, 2 - split - error)
    require(min(ratios) > 0 and abs(sum(ratios) - 2) < 1e-12, "equal mass")
    remaining, peak, stroke, integrated = energy, 0, 0, 0
    for ratio, base in zip(ratios, (75, 90)):
        if remaining <= 1e-12:
            break
        force = base * strength * ratio**1.5 * math.cos(math.radians(angle))**2
        # F(u)=F0(1+0.2u), 0<=u<=1. Work in kN m = kJ.
        u = min(1, (math.sqrt(1 + 0.4 * remaining / (force * LENGTH)) - 1) / 0.2)
        work = force * LENGTH * (u + 0.1 * u*u)
        remaining = max(0, remaining - work)
        stroke += u * LENGTH
        peak = max(peak, force * (1 + 0.2*u))
        integrated += sum(force * (1 + 0.2 * (i + 0.5) * u / 64) * LENGTH * u / 64
                          for i in range(64))
    residual = abs(energy - remaining - integrated)
    require(residual < 1e-9 and 0 <= stroke <= 2 * LENGTH, "work or stroke error")
    return {"peak_kN": peak, "stroke_m": stroke, "remaining_kJ": remaining,
            "exhausted": remaining > 1e-9, "error_kJ": residual}


def choose(scenarios):
    def score(split):
        rows = [impact(split, case) for case in scenarios]
        return (sum(r["exhausted"] for r in rows), max(r["peak_kN"] for r in rows),
                sum(r["remaining_kJ"] for r in rows))
    return min((i/100 for i in range(75, 126, 5)), key=score)


def experiment():
    train = [(s, a, e, q) for s in (0.9, 1.1) for a in (0, 20)
             for e in (-0.04, 0.04) for q in (11, 14)]
    test = [(s, a, e, q) for s in (0.83, 1, 1.15) for a in (8, 24)
            for e in (-0.06, 0, 0.06) for q in (12, 15, 17)]
    designs = {"uniform": 1, "nominal": choose([(1, 0, 0, 14)]), "robust": choose(train)}
    cases, summary = [], {}
    for name, split in designs.items():
        results = [impact(split, case) for case in test]
        summary[name + "_ratio"] = split
        summary[name + "_exhausted"] = sum(row["exhausted"] for row in results)
        summary[name + "_peak_kN"] = round(max(row["peak_kN"] for row in results), 5)
        summary[name + "_max_unabsorbed_kJ"] = round(max(row["remaining_kJ"] for row in results), 5)
        for case, row in zip(test, results):
            cases.append({"arm": name, "case": case, **row})
    require(impact(1, (1, 0, 0, 0))["peak_kN"] == 0, "zero demand")
    return {"summary": summary, "cases": cases,
            "checks": {"held_out_per_arm": len(test), "zero_demand": True,
                       "max_quadrature_error_kJ": max(r["error_kJ"] for r in cases)}}



if __name__ == "__main__":
    main()
