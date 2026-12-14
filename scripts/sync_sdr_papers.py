#!/usr/bin/env python3
"""Sync public Brando Miranda deposits from Stanford Digital Repository (SDR) into papers/.

Pure Python standard library; fail-closed on access permissions, authorship, file size,
and private-looking filenames (reusing PRIVATE_NAME_WORDS from scripts/check_site.py).
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPERS_DIR = ROOT / "papers"
CONFIG_PATH = PAPERS_DIR / "sdr_sync_config.json"
SEARCHWORKS_URL = (
    "https://searchworks.stanford.edu/catalog"
    "?f%5Bcollection%5D%5B%5D=nk071jz2236&q=%22Brando+Miranda%22&per_page=100"
)
COLLECTION_DRUID = "nk071jz2236"
REQUIRED_AUTHOR = "miranda, brando"
MAX_PDF_BYTES = 25 * 1024 * 1024  # 25 MB
UA = {"User-Agent": "Mozilla/5.0"}

sys.path.insert(0, str(ROOT / "scripts"))
from check_site import PRIVATE_NAME_WORDS  # noqa: E402


def http_get(url: str, timeout: int = 30) -> tuple[bytes, dict[str, str]]:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read(), dict(resp.headers.items())


def http_head(url: str, timeout: int = 20) -> dict[str, str]:
    req = urllib.request.Request(url, method="HEAD", headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return dict(resp.headers.items())


def discover_searchworks_druids() -> list[str]:
    raw, _ = http_get(SEARCHWORKS_URL, timeout=20)
    text = raw.decode("utf-8", errors="replace")
    found = re.findall(r"/view/([a-z]{2}\d{3}[a-z]{2}\d{4})", text)
    return [d for d in dict.fromkeys(found) if d != COLLECTION_DRUID]


def read_existing_mirrors() -> dict[str, dict[str, str]]:
    """Map existing sdr_druid -> {slug, pub_date, pdf_filename} from papers/*/index.md."""
    existing: dict[str, dict[str, str]] = {}
    if not PAPERS_DIR.is_dir():
        return existing
    for md in sorted(PAPERS_DIR.glob("*/index.md")):
        text = md.read_text(encoding="utf-8")
        m_druid = re.search(r'^sdr_druid:\s*"?([a-z]{2}\d{3}[a-z]{2}\d{4})"?\s*$', text, re.M)
        if not m_druid:
            continue
        druid = m_druid.group(1)
        m_date = re.search(r'^citation_publication_date:\s*"?([^"\n]+)"?\s*$', text, re.M)
        m_pdf = re.search(r'^pdf_filename:\s*"?([^"\n]+)"?\s*$', text, re.M)
        existing[druid] = {
            "slug": md.parent.name,
            "pub_date": m_date.group(1).strip() if m_date else "",
            "pdf_filename": m_pdf.group(1).strip() if m_pdf else "",
        }
    return existing


def load_config() -> dict:
    default = {"exclude_druids": [], "extra_druids": [], "slug_overrides": {}}
    if not CONFIG_PATH.is_file():
        return default
    data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    for k, v in default.items():
        data.setdefault(k, v)
    return data


def slugify(title: str, used_slugs: set[str]) -> str:
    norm = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode("ascii").lower()
    base = re.sub(r"[^a-z0-9]+", "-", norm).strip("-")[:60].strip("-") or "paper"
    slug = base
    n = 2
    while slug in used_slugs:
        suffix = f"-{n}"
        slug = base[: 60 - len(suffix)].strip("-") + suffix
        n += 1
    return slug


def to_display_name(last_first: str) -> str:
    if "," in last_first:
        last, first = [p.strip() for p in last_first.split(",", 1)]
        return f"{first} {last}".strip()
    return last_first.strip()


def yaml_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def sanitize_abstract(text: str) -> str:
    text = text.replace("\r\n", "\n").strip()
    text = text.replace("<", "&lt;").replace(">", "&gt;")
    text = text.replace("$", "\\$")
    return text


def has_private_word(filename: str) -> bool:
    tokens = set(re.split(r"[^a-z0-9]+", filename.lower()))
    return bool(PRIVATE_NAME_WORDS & tokens)


def pick_pub_date(cocina: dict, purl_html: str, existing_date: str) -> str:
    if existing_date:
        return existing_date
    dates = [
        d.get("value", "")
        for ev in cocina.get("description", {}).get("event", [])
        for d in ev.get("date", [])
    ]
    full_dates = sorted(d for d in dates if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d))
    if full_dates:
        return full_dates[0].replace("-", "/")
    m = re.search(r'<meta\s+name="citation_publication_date"\s+content="([^"]+)"', purl_html)
    return html.unescape(m.group(1)).strip() if m else "2026"


def build_paper_markdown(
    title: str,
    authors: list[str],
    display_authors: list[str],
    pub_date: str,
    doi: str,
    slug: str,
    pdf_name: str,
    druid: str,
    abstract: str,
) -> str:
    fm = [
        "---",
        "layout: paper",
        f"title: {yaml_str(title)}",
        f"citation_title: {yaml_str(title)}",
        "citation_authors:",
    ] + [f"  - {yaml_str(a)}" for a in authors] + [
        "display_authors:",
    ] + [f"  - {yaml_str(a)}" for a in display_authors] + [
        f"citation_publication_date: {yaml_str(pub_date)}",
        f"citation_doi: {yaml_str(doi)}",
        'citation_institution: "Stanford University"',
        f"citation_pdf_path: {yaml_str(f'/papers/{slug}/{pdf_name}')}",
        f"paper_slug: {yaml_str(slug)}",
        f"pdf_filename: {yaml_str(pdf_name)}",
        f"sdr_druid: {yaml_str(druid)}",
        "---",
        "",
        sanitize_abstract(abstract),
        "",
    ]
    return "\n".join(fm)


def build_index_markdown(entries: list[tuple[str, list[str], str, str, str, str, str]]) -> str:
    entries_sorted = sorted(entries, key=lambda e: (e[2], e[3]), reverse=True)
    lines = [
        "---",
        "layout: page",
        "title: Papers",
        "---",
        "",
        "Public preprints, technical reports, and slides deposited in the [Stanford Digital Repository (SDR)](https://sdr.stanford.edu/), mirrored here with direct Portable Document Format (PDF) files and Google Scholar citation metadata.",
        "",
    ]
    for title, d_authors, pub_date, slug, pdf_name, druid, doi in entries_sorted:
        author_line = ", ".join(d_authors[:8]) + ", et al." if len(d_authors) > 8 else ", ".join(d_authors)
        lines += [
            f"### [{title}]({{{{ site.baseurl }}}}papers/{slug}/)",
            f"*{author_line}* ({pub_date})",
            f"[**[Landing Page & Abstract]**]({{{{ site.baseurl }}}}papers/{slug}/) &nbsp;&middot;&nbsp; [**[PDF]**]({{{{ site.baseurl }}}}papers/{slug}/{pdf_name}) &nbsp;&middot;&nbsp; [**[SDR PURL]**](https://purl.stanford.edu/{druid}) &nbsp;&middot;&nbsp; [**[DOI]**](https://doi.org/{doi})",
            "",
        ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--druid", action="append", default=[], help="Extra DRUID(s) to sync immediately")
    ap.add_argument("--dry-run", action="store_true", help="Report actions without writing files")
    args = ap.parse_args()

    cfg = load_config()
    exclude = set(cfg["exclude_druids"])
    slug_overrides: dict[str, str] = dict(cfg["slug_overrides"])
    existing = read_existing_mirrors()
    used_slugs = {info["slug"] for info in existing.values()} | set(slug_overrides.values())

    candidates: list[str] = []
    for src in (discover_searchworks_druids(), list(existing.keys()), cfg["extra_druids"], args.druid):
        for d in src:
            d = d.strip().removeprefix("druid:")
            if re.fullmatch(r"[a-z]{2}\d{3}[a-z]{2}\d{4}", d) and d not in candidates:
                candidates.append(d)

    entries: list[tuple[str, list[str], str, str, str, str, str]] = []
    changes = 0

    for druid in candidates:
        if druid in exclude:
            print(f"SKIP {druid}: in exclude_druids")
            continue

        purl_raw, _ = http_get(f"https://purl.stanford.edu/{druid}", timeout=20)
        purl_html = purl_raw.decode("utf-8", errors="replace")
        cocina_raw, _ = http_get(f"https://purl.stanford.edu/{druid}.json", timeout=20)
        cocina = json.loads(cocina_raw.decode("utf-8"))

        access = cocina.get("access", {})
        if access.get("view") != "world" or access.get("download") != "world":
            print(f"SKIP {druid}: access not world ({access.get('view')}/{access.get('download')})")
            continue

        authors = [html.unescape(a).strip() for a in re.findall(r'<meta\s+name="citation_author"\s+content="([^"]+)"', purl_html)]
        if not any(a.lower() == REQUIRED_AUTHOR for a in authors):
            print(f"SKIP {druid}: Brando Miranda not in citation_author ({authors[:3]})")
            continue

        title_m = re.findall(r'<meta\s+name="citation_title"\s+content="([^"]+)"', purl_html)
        if not title_m:
            print(f"SKIP {druid}: missing citation_title")
            continue
        title = html.unescape(title_m[0]).strip()

        pdf_files = [
            f.get("filename", "")
            for res in cocina.get("structural", {}).get("contains", [])
            for f in res.get("structural", {}).get("contains", [])
            if f.get("filename", "").lower().endswith(".pdf")
        ]
        if not pdf_files:
            print(f"SKIP {druid}: no PDF file")
            continue

        prev = existing.get(druid, {})
        pdf_name = prev.get("pdf_filename") if prev.get("pdf_filename") in pdf_files else pdf_files[0]
        if has_private_word(pdf_name):
            print(f"SKIP {druid}: filename {pdf_name!r} matched PRIVATE_NAME_WORDS")
            continue

        stacks_url = f"https://stacks.stanford.edu/file/druid:{druid}/{urllib.parse.quote(pdf_name)}"
        headers = http_head(stacks_url, timeout=20)
        content_len = int(headers.get("Content-Length", headers.get("content-length", "0")) or "0")
        if content_len > MAX_PDF_BYTES:
            print(f"SKIP {druid}: PDF size {content_len} exceeds {MAX_PDF_BYTES} bytes")
            continue

        slug = slug_overrides.get(druid) or prev.get("slug") or slugify(title, used_slugs)
        used_slugs.add(slug)
        pub_date = pick_pub_date(cocina, purl_html, prev.get("pub_date", ""))
        abstract = next(
            (n.get("value", "") for n in cocina.get("description", {}).get("note", []) if n.get("type") == "abstract"),
            "",
        )
        display_authors = [to_display_name(a) for a in authors]
        doi = f"10.25740/{druid}"

        dest_dir = PAPERS_DIR / slug
        pdf_path = dest_dir / pdf_name
        md_path = dest_dir / "index.md"

        need_pdf = (not pdf_path.is_file()) or (content_len > 0 and pdf_path.stat().st_size != content_len)
        if need_pdf:
            if args.dry_run:
                print(f"DRY-RUN download {druid} -> papers/{slug}/{pdf_name} ({content_len} bytes)")
            else:
                data, dl_headers = http_get(stacks_url, timeout=60)
                exp = int(dl_headers.get("Content-Length", dl_headers.get("content-length", str(len(data)))))
                if not data.startswith(b"%PDF-") or len(data) != exp:
                    print(f"SKIP {druid}: invalid PDF download ({len(data)} vs {exp})")
                    continue
                dest_dir.mkdir(parents=True, exist_ok=True)
                pdf_path.write_bytes(data)
                print(f"DOWNLOADED {druid} -> papers/{slug}/{pdf_name} ({len(data):,} bytes)")
            changes += 1

        md_content = build_paper_markdown(title, authors, display_authors, pub_date, doi, slug, pdf_name, druid, abstract)
        if (not md_path.is_file()) or md_path.read_text(encoding="utf-8") != md_content:
            if args.dry_run:
                print(f"DRY-RUN write papers/{slug}/index.md")
            else:
                dest_dir.mkdir(parents=True, exist_ok=True)
                md_path.write_text(md_content, encoding="utf-8")
                print(f"UPDATED papers/{slug}/index.md")
            changes += 1

        entries.append((title, display_authors, pub_date, slug, pdf_name, druid, doi))

    index_path = PAPERS_DIR / "index.md"
    index_content = build_index_markdown(entries)
    if (not index_path.is_file()) or index_path.read_text(encoding="utf-8") != index_content:
        if args.dry_run:
            print("DRY-RUN update papers/index.md")
        else:
            index_path.write_text(index_content, encoding="utf-8")
            print("UPDATED papers/index.md")
        changes += 1

    print(f"SYNC DONE: {len(entries)} papers verified, {changes} changes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
