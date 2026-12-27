"""Check the saved library: counts, tags and search results. Exits 1 on failure."""

import sys

from library import (
    EXPECTED_SOURCES, SOURCE_FILE, STATUSES,
    open_collection, parse_manifest, search, status_counts,
)

# (developer question, page that must be in the top 5)
QUESTIONS = [
    ("how do I accept a payment from a customer?", "payments/accept-a-payment"),
    ("how do I charge a customer's saved card when they come back to buy again?",
     "payments/save-and-reuse"),
    ("how do I take the payment now but only capture it when the order ships?",
     "payments/place-a-hold-on-a-payment-method"),
    ("how do I refund part of a payment in python?", "refunds"),
]

failures = 0


def check(name, passed, detail=""):
    global failures
    failures += not passed
    print(f"{'PASS' if passed else 'FAIL'}  {name}{'  ' + detail if detail else ''}")


collection = open_collection()
manifest = parse_manifest(SOURCE_FILE.read_text(encoding="utf-8"))
metadatas = collection.get(include=["metadatas"])["metadatas"]
counts = status_counts(collection)
total = collection.count()
stored_pages = {m["source_page"] for m in metadatas}

check("every manifest page is stored at least once", stored_pages == set(manifest),
      f"{len(stored_pages)}/{EXPECTED_SOURCES}")
check("status counts add up to the total", sum(counts[s] for s in STATUSES) == total,
      " + ".join(f"{counts[s]} {s}" for s in STATUSES) + f" = {total}")
check("there are more pieces than sources", total > EXPECTED_SOURCES,
      f"{total} > {EXPECTED_SOURCES}")
check("every piece has exactly status and source_page",
      all(set(m) == {"status", "source_page"} for m in metadatas))
check("every piece's status matches the manifest",
      all(manifest.get(m["source_page"]) == m["status"] for m in metadatas))

for question, expected in QUESTIONS:
    print(f"\nQ: {question}")
    for label, status in (("current only", "current"), ("both statuses", None)):
        hits = search(collection, question, status=status)
        pages = [h["source_page"] for h in hits]
        print(f"  {label}:")
        for rank, hit in enumerate(hits, 1):
            print(f"    {rank}. [{hit['status']}] {hit['source_page']}  {hit['distance']:.3f}")
        # Unfiltered results are shown for comparison. Only their tags are checked.
        if status:
            rank = pages.index(expected) + 1 if expected in pages else None
            check(f"{expected} is in the top 5", rank is not None, f"rank {rank}")
        check("returned tags match the manifest",
              all(manifest[h["source_page"]] == h["status"] for h in hits))

print(f"\n{failures} checks failed" if failures else "\nAll checks passed")
sys.exit(bool(failures))
