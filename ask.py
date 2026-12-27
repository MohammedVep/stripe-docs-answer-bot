"""Search the current pages: python ask.py "how do I accept a payment?" """

import argparse

from library import open_collection, search

parser = argparse.ArgumentParser(description="Search the current Stripe docs pages.")
parser.add_argument("question")
parser.add_argument("--top", type=int, default=5)
args = parser.parse_args()

for rank, hit in enumerate(search(open_collection(), args.question, args.top), 1):
    print(f"{rank}. [{hit['status']}] {hit['source_page']}  (distance {hit['distance']:.3f})")
    print("   " + hit["text"].replace("\n", "\n   ") + "\n")
