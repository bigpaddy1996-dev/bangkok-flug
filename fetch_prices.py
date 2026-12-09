#!/usr/bin/env python3
"""Täglicher Preischeck: Condor-Direktflug FRA <-> BKK, 4 Personen, MIT Aufgabegepäck.
Datenquelle: SerpApi (Google Flights). Ergebnis -> docs/data.json und docs/history.json
"""
import json, os, re, sys, datetime as dt
from pathlib import Path
import requests

API = "https://serpapi.com/search.json"
KEY = os.environ.get("SERPAPI_KEY")
PERSONS = 4
BAG_LEGS = 2        # Gepäckgebühr gilt pro Strecke (Hin + Rück). Falls Condor pro Reise abrechnet: 1
CANDIDATES = 2      # so viele Hinflüge werden genauer geprüft (spart Suchanfragen)
OUT = Path("docs")

BASE = dict(
    engine="google_flights", hl="en", gl="de", currency="EUR",
    type=1,                       # Hin- und Rückflug
    departure_id="FRA", arrival_id="BKK",
    outbound_date="2027-08-21", return_date="2027-09-05",
    outbound_times="17,23",       # Hinflug abends: Abflug 17:00-23:59
    adults=PERSONS,
    stops=1,                      # nur Direktflüge
    include_airlines="DE",        # Condor
    api_key=KEY,
)


def serp(**extra):
    r = requests.get(API, params={**BASE, **extra}, timeout=90)
    r.raise_for_status()
    d = r.json()
    if d.get("error") and "hasn't returned any results" not in d["error"]:
        raise RuntimeError(d["error"])
    return d


def options(d):
    return (d.get("best_flights") or []) + (d.get("other_flights") or [])


def condor_nonstop(f):
    legs = f.get("flights") or []
    return len(legs) == 1 and "condor" in legs[0].get("airline", "").lower()


def leg(f):
    l = f["flights"][0]
    return {
        "flight": l.get("flight_number"),
        "from": l["departure_airport"]["id"], "to": l["arrival_airport"]["id"],
        "dep": l["departure_airport"]["time"], "arr": l["arrival_airport"]["time"],
        "duration_min": l.get("duration"),
    }


def checked_fee(lines):
    """Preis (EUR) pro Person für das 1. Aufgabegepäck. 0 = inklusive, None = unbekannt."""
    for t in lines or []:
        low = t.lower()
        if "checked" not in low:
            continue
        if "free" in low or "included" in low:
            return 0.0
        m = re.search(r"(?:€|EUR)\s*(\d+(?:[.,]\d+)?)|(\d+(?:[.,]\d+)?)\s*(?:€|EUR)", t)
        if m:
            return float((m.group(1) or m.group(2)).replace(",", "."))
    return None


def main():
    if not KEY:
        sys.exit("Umgebungsvariable SERPAPI_KEY fehlt")
    today = dt.date.today().isoformat()
    first = serp()
    cands = sorted(
        (f for f in options(first) if condor_nonstop(f) and f.get("departure_token")),
        key=lambda f: f.get("price", 1e9),
    )[:CANDIDATES]

    offers = []
    for f in cands:
        ret = serp(departure_token=f["departure_token"])
        rets = [r for r in options(ret) if condor_nonstop(r) and r.get("booking_token")]
        if not rets:
            continue
        r = min(rets, key=lambda x: x.get("price", 1e9))
        book = serp(booking_token=r["booking_token"])
        for o in book.get("booking_options", []):
            t = o.get("together")
            if not t or t.get("price") is None:
                continue
            fee = checked_fee(t.get("baggage_prices"))
            total = None if fee is None else t["price"] + fee * PERSONS * BAG_LEGS
            offers.append({
                "outbound": leg(f), "return": leg(r),
                "book_with": t.get("book_with"),
                "price": t["price"],                 # Gesamtpreis für alle Personen laut Anbieter
                "baggage_lines": t.get("baggage_prices") or [],
                "fee_per_person": fee,
                "total_with_bags": total,
                "bag_known": fee is not None,
            })

    known = sorted((o for o in offers if o["bag_known"]), key=lambda o: o["total_with_bags"])
    rest = sorted((o for o in offers if not o["bag_known"]), key=lambda o: o["price"])
    ranked = known + rest

    data = {
        "date": today,
        "updated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"),
        "persons": PERSONS,
        "status": "ok" if ranked else "keine Treffer",
        "best": ranked[0] if ranked else None,
        "others": ranked[1:4],
        "google_flights_url": (first.get("search_metadata") or {}).get("google_flights_url"),
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    hist_file = OUT / "history.json"
    hist = json.loads(hist_file.read_text()) if hist_file.exists() else []
    hist = [h for h in hist if h["date"] != today]
    if ranked:
        b = ranked[0]
        hist.append({"date": today, "price": b["price"],
                     "total": b["total_with_bags"] if b["bag_known"] else None})
    hist_file.write_text(json.dumps(hist, indent=1), encoding="utf-8")
    print(f"{today}: {data['status']}", ranked[0]["price"] if ranked else "")


if __name__ == "__main__":
    main()
