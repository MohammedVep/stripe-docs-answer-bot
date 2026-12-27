"""Split the 37 sources and load them into the stripe_docs collection."""

from library import DB_DIR, STATUSES, rebuild_collection, status_counts

collection = rebuild_collection()
counts = status_counts(collection)
pages = {m["source_page"] for m in collection.get(include=["metadatas"])["metadatas"]}

print(f"Loaded {len(pages)} sources into '{collection.name}' in {DB_DIR.name}/")
for status in STATUSES:
    print(f"  {status:<8}{counts[status]:>4} pieces")
print(f"  {'total':<8}{collection.count():>4} pieces")
