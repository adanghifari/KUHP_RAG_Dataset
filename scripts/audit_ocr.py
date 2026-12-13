"""Audit article candidates, preserve source spans, and apply explicit visual findings."""
import json
import re
from collections import Counter
from curation_common import *

ARTICLE_FILE = "data/candidates/kuhp_2023_articles.jsonl"
FINDINGS = "audit/visual_findings.jsonl"

def priority_flags(text, pages):
    flags = []
    for name, pat in {
        "penalty": r"(?i)pidana|penjara|kurungan|tahun|bulan",
        "fine_value": r"(?i)\bRp\s*[\dOIl]|kategori\s+[IVX]+",
        "negation": r"(?i)\b(?:tidak|bukan|kecuali|dilarang|tanpa)\b",
        "cross_reference": r"(?i)\b(?:pasal|ayat|huruf)\b",
        "definition": r"(?i)\b(?:adalah|yang dimaksud)\b",
        "ocr_suspect": r"(?i)\bRp[^\s]*[OIl]|\([0-9]+[lI]\b|\b(?:dalarn|nalkah|pengaluan|merrr)\b",
        "possible_layout": r"(?m)^\s*(?:BAB\s|Bagian\s|Paragraf\s|BUKU\s|SK\s*No)",
    }.items():
        if re.search(pat, text):
            flags.append(name)
    if len(pages) > 1:
        flags.append("cross_page")
    return flags

def locate(lines, e):
    return [i for i, (p, n, s) in enumerate(lines) if p == e["pdf_page"] and s.strip() == e["raw_heading"]]

def build_article_ranges(pages, report):
    lines = page_lines(pages)
    excluded = excluded_layout(pages)
    events = {h["article"]: h for h in report["heading_events"]}
    headings = {}
    for number, e in events.items():
        hits = locate(lines, e)
        if not hits:
            raise ValueError(f"Cannot locate heading {e}")
        headings[number] = hits[0]
    reviews = []
    for idx, ignored in enumerate(report["ignored_heading_candidates"], 1):
        num = ignored["article"]
        prev = events.get(num)
        hits = locate(lines, ignored)
        decision = "needs_review"
        reason = "Heading location ambiguous; no automatic reassignment"
        disposition = "unresolved"
        if prev and len(hits) == 1 and ignored["pdf_page"] == prev["pdf_page"] + 1:
            old = headings[num]
            # In the previous extraction an undotted bottom catchword was accepted.
            # Propose the next-page actual heading only if the old line is near footer.
            trailing = [s.strip() for p, _, s in lines[old+1:] if p == prev["pdf_page"] and s.strip()]
            if len(trailing) <= 2 and all(re.match(r"(?i)^SK\s*No", s) for s in trailing):
                hpage, hn, _ = lines[old]
                excluded[hpage, hn] = "previous_page_catchword_candidate"
                headings[num] = hits[0]
                disposition = "candidate_actual_heading"
                reason = "Previous accepted heading is at page end before footer; ignored occurrence starts next page body. Candidate boundary reassigned; visual adjudication required."
        elif prev and hits and ignored["raw_heading"].endswith(".") and ignored["pdf_page"] >= prev["pdf_page"]:
            disposition = "candidate_inline_reference"
            reason = "Out-of-sequence reference with sentence-ending punctuation; retain in article text pending visual adjudication."
        reviews.append({"review_id": f"heading:{idx:03}", "review_type": "ignored_heading",
                        "unit_id": f"UU-1-2023:pasal-{num}", **provenance("UU-1-2023", [ignored["pdf_page"]] + ([prev["pdf_page"]] if prev else [])),
                        "source_event": ignored, "previous_heading": prev,
                        "disposition": disposition, "review_status": decision, "reason": reason})
    ordered = [(n, headings[n]) for n in range(1,625)]
    if any(b <= a for (_, a), (_, b) in zip(ordered, ordered[1:])):
        raise ValueError("Proposed article headings out of sequence")
    ranges = {}
    for idx, (number, start) in enumerate(ordered):
        end = ordered[idx+1][1] if idx+1 < len(ordered) else len(lines)
        portion = lines[start+1:end]
        content = [line for line in portion if (line[0],line[1]) not in excluded]
        raw = "\n".join(s for _,_,s in portion)
        text = "\n".join(s for _,_,s in content).strip()
        ranges[number] = (lines[start], portion, raw, text)
    return ranges, reviews

PARA = re.compile(r"^\s*(\(\s*[0-9OIlTSs]{1,3}\s*[)lI]|\([2-9]1(?=\s)|[lI][0-9OIlTSs]{1,3}[lI])\s*(.*)$")
LETTER = re.compile(r"^\s*([a-z])\.\s+(.*)$")

def subunits(article):
    """Candidate anchors for explicit paragraph/letter markers; never resolve duplicate IDs by guess."""
    root = article["unit_id"]
    current_para = None
    groups = []
    current = None
    for line in article["text"].splitlines():
        m = PARA.match(line)
        h = LETTER.match(line)
        if m:
            n = label_number(m.group(1))
            if n is None:
                current = None
                current_para = None
                continue
            current_para = f"{root}:ayat-{n}"
            current = {"unit_id":current_para,"unit_type":"ayat","parent_id":root,"paragraph":n,"heading_raw":m.group(1),"parts":[line]}
            groups.append(current)
        elif h:
            parent = current_para or root
            current = {"unit_id":f"{parent}:huruf-{h.group(1)}","unit_type":"huruf","parent_id":parent,"letter":h.group(1),"heading_raw":h.group(1)+".","parts":[line]}
            groups.append(current)
        elif current:
            current["parts"].append(line)
    counts = Counter(x["unit_id"] for x in groups)
    result = []
    for row in groups:
        if counts[row["unit_id"]] != 1 or counts.get(row["parent_id"],1) != 1:
            continue
        row["text"] = "\n".join(row.pop("parts")).strip()
        row.update(provenance(article["law_id"], article["pdf_pages"]))
        row.update(article=article["article"], review_status="needs_review",
                   source_scope="article_anchor_candidate", source_spans=article["source_spans"])
        result.append(row)
    return result

def main():
    check_source()
    pages = read_jsonl("data/pages/UU-1-2023.jsonl")[:229]
    report = json.loads((ROOT/"audit/extraction_report.json").read_text(encoding="utf8"))
    originals = {x["article"]:x for x in read_jsonl(ARTICLE_FILE)}
    pilots = {int(x["article"]):x for x in read_jsonl("data/reference/pilot_articles.jsonl")}
    manual = read_jsonl(FINDINGS)
    article_findings = {x["article"]:x for x in manual if x["review_type"]=="article"}
    heading_findings = {x["review_id"]:x for x in manual if x["review_type"]=="ignored_heading"}
    ranges, heading_reviews = build_article_ranges(pages, report["articles_2023"])
    units, reviews, corrections, quarantine = [], [], [], []
    for review in heading_reviews:
        if review["review_id"] in heading_findings:
            finding = heading_findings[review["review_id"]]
            review.update({k:finding[k] for k in ["review_status","disposition","reason","reviewed_at","reviewer"]})
            if finding["source_sha256"] != review["source_sha256"]:
                raise ValueError("Heading evidence source hash differs")
            if finding["disposition"] == "actual_heading_reassigned":
                corrections.append({"correction_id": "correction:"+review["review_id"],
                    "correction_type":"heading_boundary", "unit_id":review["unit_id"],
                    **provenance(review["law_id"],review["pdf_pages"]),
                    "before":review["previous_heading"]["raw_heading"],"after":review["source_event"]["raw_heading"],
                    "before_pdf_page":review["previous_heading"]["pdf_page"],"after_pdf_page":review["source_event"]["pdf_page"],
                    "reason":finding["reason"],"reviewed_at":finding["reviewed_at"],"reviewer":finding["reviewer"]})
        else:
            quarantine.append({**review, "review_status":"quarantined", "reason":"Visual adjudication pending: "+review["reason"]})
        reviews.append(review)
    for number in range(1,625):
        src = originals[number]
        heading, lines, raw, proposed = ranges[number]
        evidence_pages = sorted({heading[0], *(p for p,_,s in lines if s.strip())})
        decision = article_findings.get(number)
        text = proposed
        status = "needs_review"
        if decision:
            if decision["source_sha256"] != src["source_sha256"]:
                raise ValueError("Visual evidence source hash differs")
            text = decision["text"]
            evidence_pages = decision["pdf_pages"]
            status = "verified_source"
            if compact(src["text"]) != compact(text):
                corrections.append({"correction_id":f"correction:article-{number}","unit_id":src["unit_id"],
                    **provenance(src["law_id"], evidence_pages),"before":src["text"],"after":text,
                    "reason":decision["reason"],"reviewed_at":decision["reviewed_at"],"reviewer":decision["reviewer"],
                    "evidence_pdf_pages":decision.get("boundary_evidence_pages",evidence_pages)})
        item = {"unit_id":src["unit_id"],"unit_type":"pasal","parent_id":None, "article":number,
                **provenance(src["law_id"], evidence_pages),"heading_raw":heading[2].strip(),
                "raw_text":raw,"text":text,"raw_source_spans":spans([heading]+lines),
                "source_spans":spans([line for line in [heading]+lines if line[0] in evidence_pages]),
                "review_status":status,"source_scope":"normative_source_2023_not_effective_snapshot",
                "priority_flags":priority_flags(proposed,evidence_pages)}
        units.append(item)
        reviews.append({"review_id":f"article:{number:03}", "review_type":"article","unit_id":item["unit_id"],
            **provenance(src["law_id"], evidence_pages),"review_status":status,
            "priority_flags":item["priority_flags"], "reason":decision["reason"] if decision else "Candidate structural processing only; full visual comparison pending.",
            "reviewed_at":decision["reviewed_at"] if decision else None, "reviewer":decision["reviewer"] if decision else None})
        units.extend(subunits(item))
        if number in pilots:
            pilot = pilots[number]
            reviews.append({"review_id":f"pilot:{number:03}","review_type":"pilot_comparison","unit_id":item["unit_id"],
                **provenance(src["law_id"], evidence_pages),"review_status":status,
                "original_similarity":next(x["normalized_similarity"] for x in report["pilot_comparison"] if int(x["article"])==number),
                "candidate_text":src["text"],"pilot_text":pilot["text"],"resolved_text":text if decision else None,
                "reason":decision["reason"] if decision else "Visual review pending",
                "reviewed_at":decision["reviewed_at"] if decision else None,"reviewer":decision["reviewer"] if decision else None})
    write_jsonl("data/curated/normative_units.jsonl",units)
    write_jsonl("audit/reviews.jsonl",reviews)
    write_jsonl("audit/corrections.jsonl",corrections)
    write_jsonl("audit/quarantine.jsonl",quarantine)
    print("normative",Counter(x["unit_type"] for x in units),"articles",Counter(x["review_status"] for x in units if x["unit_type"]=="pasal"),"heading",Counter(x["disposition"] for x in heading_reviews))

if __name__ == "__main__":
    main()
