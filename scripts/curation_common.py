"""Shared provenance utilities for Task 1–2. No OCR text is promoted by parsing."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATUSES = {"needs_review", "verified_source", "quarantined"}
REVIEW_DATE = "2026-12-13"
REVIEWER = "OpenAI assistant (visual PDF review)"

def read_jsonl(path):
    with (ROOT / path).open(encoding="utf-8-sig") as f:
        return [json.loads(line) for line in f if line.strip()]

def write_jsonl(path, rows):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    with temp.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    temp.replace(path)

def manifest():
    return {s["id"]: s for s in json.loads((ROOT / "source_manifest.json").read_text(encoding="utf-8"))["sources"]}

def check_source():
    sources = manifest()
    for law, src in sources.items():
        actual = hashlib.sha256((ROOT / src["local_path"]).read_bytes()).hexdigest()
        if actual != src["sha256"]:
            raise ValueError(f"Source hash differs: {law}")
        pages = read_jsonl(f"data/pages/{law}.jsonl")
        if [p["pdf_page"] for p in pages] != list(range(1, src["pdf_pages"] + 1)):
            raise ValueError(f"Page coverage differs: {law}")
        for page in pages:
            if page["source_sha256"] != actual or hashlib.sha256(page["raw_text"].encode()).hexdigest() != page["text_sha256"]:
                raise ValueError(f"Page hash differs: {law} {page['pdf_page']}")
    return sources

def provenance(law, pages):
    src = manifest()[law]
    return {"law_id": law, "source_version": law, "source_sha256": src["sha256"],
            "official_url": src["official_url"], "pdf_pages": sorted(set(pages))}

def page_lines(pages):
    return [(p["pdf_page"], i, line) for p in pages for i, line in enumerate(p["raw_text"].splitlines(), 1)]

def spans(lines):
    result = []
    for p, n, _ in lines:
        if result and result[-1]["pdf_page"] == p and result[-1]["line_end"] == n-1:
            result[-1]["line_end"] = n
        else:
            result.append({"pdf_page": p, "line_start": n, "line_end": n})
    return result

def compact(s):
    return re.sub(r"\s+", " ", s).strip()

def line_kind(lines):
    """Conservative layout exclusions. Retain uncertain text in candidate."""
    nonempty = [i for i, (_, _, s) in enumerate(lines) if s.strip()]
    reasons = {}
    for i in nonempty[:5]:
        s=lines[i][2].strip()
        previous=[j for j in nonempty[:5] if j<i]
        if re.fullmatch(r"[-–]?\s*[0-9OIlTta]{1,4}\s*[-–]?",s) and (previous or "-" in s):
            if previous and any(re.search(r"(?i)INDONESIA|PRESIDEN",lines[j][2]) for j in previous):
                for j in previous+[i]:
                    reasons[j]="running_header_candidate"
    for i in nonempty:
        s = lines[i][2].strip()
        if re.match(r"(?i)^SK\s*No\s*", s):
            reasons[i] = "source_footer_candidate"
        elif re.match(r"(?i)^TAMBAHAN LEMBARAN NEGARA",s):
            reasons[i] = "publication_metadata_candidate"
        elif i in nonempty[:4] and re.fullmatch(r"(?:[^a-z]{0,25}INDONESIA|PRESIDEN)",s):
            reasons[i]="running_header_candidate"
        elif i in nonempty[-4:] and re.search(r"(?:\.\s*){3,}$",s):
            reasons[i]="continuation_marker_candidate"
    return reasons

def excluded_layout(pages):
    excluded = {}
    for p in pages:
        lines = page_lines([p])
        for i, kind in line_kind(lines).items():
            _, n, _ = lines[i]
            excluded[p["pdf_page"], n] = kind
    return excluded

# OCR substitutions are ONLY for structural labels; text remains untouched.
def structural_number(raw):
    s = re.sub(r"\s+", "", raw).upper().translate(str.maketrans({"O":"0", "I":"1", "L":"1", "T":"7", "S":"5"}))
    return int(s) if s.isdigit() else None

def label_number(raw):
    s = re.sub(r"\s+", "", raw.strip())
    if s.startswith(("(", "[", "Q")):
        s = s[1:]
        if s.endswith((")", "]", "l", "I")):
            s=s[:-1]
        elif len(s)==2 and s.endswith("1"):
            s=s[:-1]  # OCR '(21' candidate for '(2)', never changes normative text
    elif len(s)>=3 and s[0] in "lI" and s[-1] in "lI":
        s=s[1:-1]
    return structural_number(s) if re.fullmatch(r"[0-9OIlTSs]{1,3}",s) else None
