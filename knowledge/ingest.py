"""Book ingestion: parse -> structure-aware chunks -> embed -> vector store.

Supports PDF (pymupdf), EPUB (ebooklib + BeautifulSoup) and TXT. Metadata comes
from books/MANIFEST.yaml when present, otherwise is derived from the filename.
Ingestion is idempotent by file SHA-256: re-running skips books already stored.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

import paths
from .store import Embedder, VectorStore

SUPPORTED = {".pdf", ".epub", ".txt", ".md"}
CHUNK_CHARS = 3000
OVERLAP_CHARS = 450
CHAPTER_RE = re.compile(r"^(chapter|part|section)\b", re.IGNORECASE)
HEADING_RE = re.compile(r"^[A-Z][A-Za-z0-9 ,'\-:&]{2,70}$")


@dataclass
class Segment:
    chapter: str
    page: int | None
    text: str


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest(books_dir: Path) -> dict[str, dict]:
    mf = books_dir / "MANIFEST.yaml"
    if not mf.exists():
        return {}
    data = yaml.safe_load(mf.read_text()) or {}
    out = {}
    for entry in data.get("books", []) or []:
        out[entry["file"]] = entry
    return out


def _title_from_filename(path: Path) -> str:
    stem = path.stem
    stem = re.sub(r"^[0-9]+_[0-9]+", "", stem)
    stem = stem.replace("_", " ").strip()
    return stem or path.stem


def parse_txt(path: Path) -> list[Segment]:
    text = path.read_text(errors="ignore")
    return [Segment(chapter="", page=None, text=text)]


def parse_pdf(path: Path) -> list[Segment]:
    try:
        import pymupdf as fitz  # current API
    except ImportError:  # pragma: no cover - older pymupdf
        import fitz

    segs: list[Segment] = []
    with fitz.open(path) as doc:
        for pno, page in enumerate(doc, start=1):
            segs.append(Segment(chapter="", page=pno, text=page.get_text("text")))
    return segs


def parse_epub(path: Path) -> list[Segment]:
    import ebooklib
    from bs4 import BeautifulSoup
    from ebooklib import epub

    book = epub.read_epub(str(path))
    segs: list[Segment] = []
    for item in book.get_items_of_type(ebooklib.ITEM_DOCUMENT):
        soup = BeautifulSoup(item.get_content(), "html.parser")
        title = ""
        h = soup.find(["h1", "h2", "h3"])
        if h:
            title = h.get_text(" ", strip=True)
        segs.append(Segment(chapter=title, page=None, text=soup.get_text(" ", strip=True)))
    return segs


PARSERS = {".pdf": parse_pdf, ".epub": parse_epub, ".txt": parse_txt, ".md": parse_txt}


def parse_book(path: Path) -> list[Segment]:
    return PARSERS[path.suffix.lower()](path)


def _split_paragraphs(text: str) -> list[str]:
    paras = re.split(r"\n\s*\n", text)
    out = []
    for p in paras:
        p = re.sub(r"[ \t]+", " ", p).strip()
        if p:
            out.append(p)
    return out


def chunk_segments(segments: list[Segment], chunk_chars: int = CHUNK_CHARS,
                   overlap_chars: int = OVERLAP_CHARS) -> list[dict]:
    """Structure-aware chunking: headings update the chapter label; paragraph
    text is packed to ~chunk_chars with a tail overlap for context."""
    chunks: list[dict] = []
    chapter = ""
    buf = ""
    buf_page = None
    buf_chapter = ""

    def flush():
        nonlocal buf, buf_page, buf_chapter
        if buf.strip():
            chunks.append({
                "chapter": buf_chapter,
                "page": buf_page,
                "text": buf.strip(),
            })
        if buf.strip() and overlap_chars > 0:
            tail = buf[-overlap_chars:]
            buf = tail
            # keep page/chapter for the overlapping tail
        else:
            buf = ""
            buf_page = None
            buf_chapter = ""

    for seg in segments:
        for para in _split_paragraphs(seg.text):
            if len(para) <= 80 and (CHAPTER_RE.match(para) or HEADING_RE.match(para)) and not para.endswith("."):
                chapter = para
            if buf == "":
                buf_page = seg.page
                buf_chapter = chapter
            if len(buf) + len(para) + 2 > chunk_chars and buf:
                flush()
                if buf:  # overlap tail retained
                    buf_page = seg.page
                    buf_chapter = chapter
            buf += ("\n\n" if buf else "") + para
    flush()
    # drop pure-overlap duplicates
    seen = set()
    unique = []
    for c in chunks:
        key = c["text"][:200]
        if key in seen:
            continue
        seen.add(key)
        unique.append(c)
    return unique


def ingest_file(path: Path, store: VectorStore, embedder: Embedder,
                manifest: dict | None = None, verbose: bool = False,
                batch: int = 64, max_chunks: int | None = None) -> int:
    sha = sha256_file(path)
    if store.book_sha_present(sha):
        if verbose:
            print(f"skip (already indexed): {path.name}", flush=True)
        return 0
    try:
        rel_key = str(path.relative_to(paths.ROOT))
    except ValueError:
        rel_key = str(path)
    meta = (manifest or {}).get(rel_key, {}) or (manifest or {}).get(path.name, {})
    title = meta.get("title") or _title_from_filename(path)
    author = meta.get("author", "")
    topics = meta.get("topics", []) or []
    segments = parse_book(path)
    chunks = chunk_segments(segments)
    if max_chunks is not None:
        chunks = chunks[:max_chunks]
    if not chunks:
        return 0
    for start in range(0, len(chunks), batch):
        part = chunks[start:start + batch]
        texts = [c["text"] for c in part]
        embeddings = embedder.embed(texts)
        ids = [f"{sha[:16]}:{start + i}" for i in range(len(part))]
        metadatas = [{
            "sha256": sha,
            "book": path.name,
            "title": title,
            "author": author,
            "chapter": c["chapter"][:200],
            "page": int(c["page"]) if c["page"] is not None else -1,
            "topics": ", ".join(topics),
        } for c in part]
        store.add(ids, embeddings, texts, metadatas)
    if verbose:
        print(f"indexed {len(chunks):5d} chunks  {path.name}", flush=True)
    return len(chunks)


def ingest_library(books_dir: Path | None = None, store: VectorStore | None = None,
                   embedder: Embedder | None = None, verbose: bool = True) -> dict:
    books_dir = books_dir or paths.BOOKS
    if store is None or embedder is None:
        from .store import ChromaStore, FastEmbedder

        store = store or ChromaStore()
        embedder = embedder or FastEmbedder()
    manifest = load_manifest(books_dir)
    files = [p for p in sorted(books_dir.iterdir()) if p.suffix.lower() in SUPPORTED]
    total_chunks = 0
    indexed = 0
    skipped = 0
    errors: list[str] = []
    for i, path in enumerate(files, start=1):
        try:
            n = ingest_file(path, store, embedder, manifest, verbose=verbose)
        except Exception as exc:  # keep going: one bad file must not abort
            errors.append(f"{path.name}: {exc}")
            if verbose:
                print(f"ERROR {path.name}: {exc}", flush=True)
            continue
        if n == 0:
            skipped += 1
        else:
            indexed += 1
            total_chunks += n
        if verbose:
            print(f"[{i}/{len(files)}] store_chunks={store.count()}", flush=True)
    return {
        "files_found": len(files),
        "books_indexed": indexed,
        "books_skipped": skipped,
        "chunks_added": total_chunks,
        "total_chunks_in_store": store.count(),
        "errors": errors,
    }
