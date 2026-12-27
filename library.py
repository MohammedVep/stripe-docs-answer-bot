"""Shared code for the Stripe docs library: parse, split, load, search."""

import re
from collections import Counter
from pathlib import Path

import chromadb
from chromadb.config import Settings
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

ROOT = Path(__file__).resolve().parent
SOURCE_FILE = ROOT / "data" / "stripe_docs_slice.md"
DB_DIR = ROOT / "chroma_db"
COLLECTION = "stripe_docs"
EXPECTED_SOURCES = 37
STATUSES = ("current", "older")
CURRENT_ONLY = {"status": "current"}  # ChromaDB filter. Every search uses it.

# The default model (all-MiniLM-L6-v2) reads at most 256 tokens and ignores the
# rest, so pieces stay well below that.
MAX_CHARS = 500


def parse_manifest(text):
    """Return {source_page: status} from the manifest table."""
    rows = re.findall(r"^\| (\S+) \| (?:docs page|module) \| (\S+) \|$", text, re.M)
    manifest = dict(rows)
    if len(rows) != EXPECTED_SOURCES or len(manifest) != EXPECTED_SOURCES:
        raise ValueError(f"Expected {EXPECTED_SOURCES} unique manifest rows, found {len(rows)}")
    bad = {page: status for page, status in manifest.items() if status not in STATUSES}
    if bad:
        raise ValueError(f"Unknown status in manifest: {bad}")
    return manifest


def parse_sources(text):
    """Return [(source_page, status_line, title, body)] for every source section."""
    sources = []
    for section in re.split(r"^## source_page: ", text, flags=re.M)[1:]:
        match = re.match(r"(\S+)\nstatus: (\S+)\ntitle: ([^\n]+)\n(.*)", section, re.S)
        if not match:
            raise ValueError(f"Badly formed section: {section[:60]!r}")
        page, status, title, body = match.groups()
        sources.append((page, status, title.strip(), body.strip()))
    return sources


def split_blocks(body):
    """Split a page into paragraphs and code blocks, keeping code blocks whole.

    Only a code block over MAX_CHARS is divided, at its blank lines, and each
    part is fenced again.
    """
    blocks = []
    for part in re.split(r"(^```.*?^```$)", body, flags=re.S | re.M):
        if not part.startswith("```"):
            blocks += [p.strip() for p in re.split(r"\n\s*\n", part) if p.strip()]
        elif len(part) <= MAX_CHARS:
            blocks.append(part)
        else:
            fence, code = part.split("\n", 1)
            code = code.rsplit("\n", 1)[0]
            blocks += [f"{fence}\n{c}\n```" for c in re.split(r"\n\s*\n", code) if c.strip()]
    return blocks


def split_page(title, body):
    """Pack neighbouring blocks into pieces. Every piece starts with the page title."""
    pieces, packed = [], ""
    for block in split_blocks(body):
        candidate = f"{packed}\n\n{block}" if packed else block
        if packed and len(title) + 2 + len(candidate) > MAX_CHARS:
            pieces.append(packed)
            packed = block
        else:
            packed = candidate
    if packed:
        pieces.append(packed)
    return [f"{title}\n\n{piece}" for piece in pieces]


def build_pieces(text):
    """Return (ids, documents, metadatas). Status always comes from the manifest."""
    manifest = parse_manifest(text)
    sources = parse_sources(text)
    pages = [page for page, *_ in sources]
    if len(pages) != len(set(pages)) or set(pages) != set(manifest):
        raise ValueError(f"Sections and manifest differ: {set(pages) ^ set(manifest)}")

    ids, documents, metadatas = [], [], []
    for page, status_line, title, body in sources:
        status = manifest[page]
        if status_line != status:
            raise ValueError(f"{page}: section says {status_line}, manifest says {status}")
        pieces = split_page(title, body)
        if not pieces:
            raise ValueError(f"{page}: no text to load")
        for number, piece in enumerate(pieces):
            ids.append(f"{page}#{number}")
            documents.append(piece)
            metadatas.append({"status": status, "source_page": page})
    return ids, documents, metadatas


def get_client():
    return chromadb.PersistentClient(
        path=str(DB_DIR), settings=Settings(anonymized_telemetry=False)
    )


def rebuild_collection():
    """Replace the stripe_docs collection with a fresh load of the source file."""
    # Parse and embed first, so a failure there leaves the existing collection alone.
    ids, documents, metadatas = build_pieces(SOURCE_FILE.read_text(encoding="utf-8"))
    embed = DefaultEmbeddingFunction()
    embeddings = embed(documents)
    client = get_client()
    if COLLECTION in [c.name for c in client.list_collections()]:
        client.delete_collection(COLLECTION)
    collection = client.create_collection(
        COLLECTION,
        embedding_function=embed,
        configuration={"hnsw": {"space": "cosine"}},
    )
    collection.add(
        ids=ids, documents=documents, metadatas=metadatas, embeddings=embeddings
    )
    return collection


def open_collection():
    try:
        return get_client().get_collection(
            COLLECTION, embedding_function=DefaultEmbeddingFunction()
        )
    except chromadb.errors.NotFoundError:
        raise SystemExit("The library is empty. Run: python load.py")


def status_counts(collection):
    """Count the stored pieces per status, read back from ChromaDB."""
    metadatas = collection.get(include=["metadatas"])["metadatas"]
    return Counter(m["status"] for m in metadatas)


def search(collection, question, top=5):
    """Return the closest current pieces, best first. Older pages are never searched.

    Older pages often repeat a developer's wording almost exactly, so on distance
    alone they can beat the current page.
    """
    found = collection.query(
        query_texts=[question],
        n_results=top,
        where=CURRENT_ONLY,
        include=["documents", "metadatas", "distances"],
    )
    return [
        {**meta, "distance": distance, "text": text}
        for meta, distance, text in zip(
            found["metadatas"][0], found["distances"][0], found["documents"][0]
        )
    ]
