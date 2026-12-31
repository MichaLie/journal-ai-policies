#!/usr/bin/env python3
"""Compare what we just fetched against what a human last signed off, and emit a
REVIEW QUEUE. This is the product; everything else serves it.

WHY ADJUDICATED, NOT PREVIOUS. The first version of this file compared each fetch
to the one immediately before it. That meant an unread change was overwritten on
the next run and lost forever: miss one month and a policy change disappears
silently. That is precisely how TRANSPOSE — the closest precedent to this project
— went from 2,376 entries a year to nothing while still serving a live page.
So the comparison is against `adjudicated_sha256`, stored in the entity YAML,
which changes only when a person edits the record.

DELIBERATELY NOT AUTOMATED: a changed hash produces a review item, never an
edited record. The dataset's only asset is that a person stood behind every quote.

Exit codes: 0 nothing to do · 2 items awaiting adjudication · 1 error.
"""
from __future__ import annotations
import json, sys
from common import SNAPSHOTS, load_entities, today


def main() -> int:
    review, unchanged, new, never, orphans, moved = [], 0, 0, [], [], []
    retrieval, manual, unsigned = [], [], []
    stamp = today().isoformat()
    known = set()

    for e in load_entities():
        for s in e.get("sources", []):
            key = f"{e['id']}/{s['id']}"
            known.add(key)
            method = s.get("fetch_method", "http")
            if method in ("archive", "browser", "manual"):
                verified = s.get("last_live_verified") if method == "archive" else s.get("last_verified")
                if str(verified or "") < stamp or not s.get("url"):
                    manual.append({"source": key, "url": s.get("live_url") or s.get("url"),
                                   "last_live_verified": str(verified) if verified else None,
                                   "reason": "A current live read is required; stored evidence is historical."})
            attempt_path = SNAPSHOTS / e["id"] / s["id"] / "attempt.json"
            if attempt_path.exists():
                attempt = json.loads(attempt_path.read_text(encoding="utf-8"))
                if attempt.get("status") == "failed":
                    retrieval.append({"source": key, **attempt})
            meta_path = SNAPSHOTS / e["id"] / s["id"] / "meta.json"
            if not meta_path.exists():
                never.append(key)
                continue
            m = json.loads(meta_path.read_text(encoding="utf-8"))
            if method == "http" and str(m.get("fetched", "")) < stamp and not any(r["source"] == key for r in retrieval):
                retrieval.append({"source": key, "status": "stale_fetch", "detail": "No successful fetch today", "url": s.get("url")})

            # A URL edited in the YAML would otherwise diff the new page against
            # the old page's hash — a guaranteed false CHANGED, indistinguishable
            # from real drift.
            if m.get("url") and s.get("url") and m["url"] != s["url"]:
                moved.append((key, m["url"], s["url"]))
                continue

            adjudicated = s.get("adjudicated_sha256")
            if not adjudicated:
                new += 1
                history = m.get("history") or []
                first = history[0] if history else m
                unsigned.append({
                    "source": key, "url": s.get("live_url") or s.get("url"),
                    "first_surviving_capture": first.get("fetched"), "fetched": m.get("fetched"),
                    "differs_from_first": bool(first.get("text_sha256") and m.get("text_sha256")
                                               and first["text_sha256"] != m["text_sha256"]),
                })
                continue
            if m.get("text_sha256") == adjudicated:
                unchanged += 1
            else:
                review.append({
                    "entity": e["id"], "entity_name": e["name"], "source": s["id"],
                    "url": m.get("url"), "signed_off": adjudicated[:12],
                    "now": (m.get("text_sha256") or "")[:12], "fetched": m.get("fetched"),
                    "axes_to_recheck": sorted({p["axis"] for p in e.get("policies", [])
                                               for ev in p.get("evidence", [])
                                               if ev["source"] == s["id"]}),
                })

    # Snapshots on disk for sources no longer declared: reusing the id later
    # would resurrect a stale hash.
    if SNAPSHOTS.exists():
        for ed in SNAPSHOTS.iterdir():
            if not ed.is_dir():
                continue
            for sd in ed.iterdir():
                if sd.is_dir() and f"{ed.name}/{sd.name}" not in known:
                    orphans.append(f"{ed.name}/{sd.name}")

    out = {"generated": stamp, "review_queue": review, "unchanged": unchanged,
           "never_fetched": never, "awaiting_first_signoff": new,
           "unsigned_sources": unsigned, "url_changed": moved, "orphan_snapshots": orphans,
           "retrieval_failures": retrieval, "live_review_due": manual}
    SNAPSHOTS.mkdir(parents=True, exist_ok=True)
    (SNAPSHOTS / "review-queue.json").write_text(json.dumps(out, indent=2), encoding="utf-8")

    print(f"\nstored hashes unchanged {unchanged} · awaiting first sign-off {new} · never fetched {len(never)} "
          f"· TO REVIEW {len(review)}")
    for r in review:
        print(f"\n  {r['entity_name']} — {r['source']}")
        print(f"    {r['url']}")
        print(f"    signed off {r['signed_off']} -> now {r['now']}  (fetched {r['fetched']})")
        print(f"    re-check: {', '.join(r['axes_to_recheck']) or 'no axis cites this source'}")
    for item in unsigned:
        if item["differs_from_first"]:
            print(f"  UNSIGNED CHANGE {item['source']} since earliest retained capture "
                  f"{item['first_surviving_capture']} (not a signed baseline)\n    {item['url']}")
    for key, was, now in moved:
        print(f"\n  URL CHANGED {key}\n    was {was}\n    now {now}\n"
              f"    Re-fetch, then re-read the quotes: the hash chain has been reset.")
    if orphans:
        print(f"\n  orphan snapshots (source removed from YAML): {', '.join(orphans)}")
    for r in retrieval:
        print(f"\n  RETRIEVAL FAILED {r['source']}: {r.get('detail')}\n    {r.get('url')}")
    for r in manual:
        print(f"\n  LIVE REVIEW DUE {r['source']} (last read {r['last_live_verified'] or 'never'})\n    {r['url']}")
    for key in never:
        print(f"\n  NO SNAPSHOT {key}")
    pending = review or moved or new or never or orphans or retrieval or manual
    if not pending:
        print("\n  Nothing to adjudicate.")
    return 2 if pending else 0


if __name__ == "__main__":
    sys.exit(main())
