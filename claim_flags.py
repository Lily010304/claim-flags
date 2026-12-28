"""Flags medical insurance claim lines worth a human look. Every flag says why. Amounts are in fils. Codes are sample data."""
from datetime import date
from statistics import median

PANELS = {"LAB-LIPID": ({"LAB-CHOL", "LAB-HDL", "LAB-TRIG"}, 9000)}   # panel: (parts, panel price)
MIN_DAYS = {"LAB-HBA1C": 90}                                          # earliest sensible repeat

def flag(claims, outlier_ratio=2.0, min_lines=3):
    """claims: dicts with id, member, provider, day (date), code, fils. Returns (claim_ids, rule, reason)."""
    flags, seen, last = [], {}, {}
    ordered = sorted(claims, key=lambda c: (c["day"], c["id"]))
    for c in ordered:
        key = (c["member"], c["provider"], c["day"], c["code"], c["fils"])
        if key in seen:
            flags.append(([seen[key], c["id"]], "duplicate", "same member, provider, day, code and amount"))
            continue
        seen[key] = c["id"]
        gap, mk = MIN_DAYS.get(c["code"]), (c["member"], c["code"])
        if gap and mk in last:
            days = (c["day"] - last[mk][0]).days
            if days < gap:
                flags.append(([last[mk][1], c["id"]], "too_soon", f"{c['code']} repeated after {days} days, expected {gap}"))
        last[mk] = (c["day"], c["id"])
    visits = {}
    for c in ordered:
        visits.setdefault((c["member"], c["provider"], c["day"]), {}).setdefault(c["code"], c)
    for codes in visits.values():
        for panel, (parts, price) in PANELS.items():
            if parts <= codes.keys():
                billed = sum(codes[p]["fils"] for p in parts)
                if billed > price:
                    flags.append((sorted(codes[p]["id"] for p in parts), "unbundled",
                                  f"billed separately {billed} fils, {panel} is {price}"))
    by_code = {}
    for c in ordered:
        by_code.setdefault(c["code"], {}).setdefault(c["provider"], []).append(c)
    for code, providers in by_code.items():
        for name, lines in providers.items():
            others = [x["fils"] for p, ls in providers.items() if p != name for x in ls]
            if len(lines) >= min_lines and len(others) >= min_lines:
                mine, peer = median(x["fils"] for x in lines), median(others)
                if mine > outlier_ratio * peer:
                    flags.append(([x["id"] for x in lines], "price_outlier",
                                  f"{name} median {mine} fils for {code}, peers {peer}"))
    return flags

if __name__ == "__main__":
    mk = lambda i, code, fils, day=1: {"id": i, "member": "M1", "provider": "Clinic A", "day": date(2026, 3, day), "code": code, "fils": fils}
    for f in flag([mk(1, "LAB-CHOL", 4000), mk(2, "LAB-HDL", 4000), mk(3, "LAB-TRIG", 4000), mk(4, "LAB-TRIG", 4000), mk(5, "LAB-HBA1C", 7000), mk(6, "LAB-HBA1C", 7000, 20)]):
        print(f)
