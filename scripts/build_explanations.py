"""Split explanation pages into provenance-preserving candidate units, without legal consolidation."""
import re
from collections import Counter
from curation_common import *

ARTICLE = re.compile(r"(?i)^['`]?\s*pa(?:sa[l1iI7T\]\|Jt]|seJ|sJ|sd|sl|sel|sa|sp\.l|sc\.l)\s*([0-9OIlT ]{1,6})([A-Z]?)$")
ROMAN = re.compile(r"(?i)^Pasal\s+(I|II|III|IV|V|VI|VII|VIII|IX)$")
PARAGRAPH = re.compile(r"(?i)^Aya[t rl]\s*([()\[\]lI0-9OISTsQ ]{1,10})$")
LETTER = re.compile(r"(?i)^(?:Huruf|Hurrf|Hunrf|Humf)\s*([a-z])$")
NUMBER = re.compile(r"(?i)^(?:Angka|Anak|Ang\)\<a|Ar:gka)\s*([0-9OIlT ]{1,6})$")
NUMBERED = re.compile(r"^[IV\[\]. ]+PASAL\s*DEMI\s*PASAL$",re.I)

def heading(s, law, roman):
    if law=="UU-1-2026":
        m=ROMAN.fullmatch(s)
        if m:
            return "roman", m.group(1).upper()
    m = ARTICLE.fullmatch(s)
    if m:
        n=structural_number(m.group(1))
        if n is not None:
            return "article",str(n)+m.group(2).upper()
    m=PARAGRAPH.fullmatch(s)
    if m:
        token=m.group(1).strip().replace("Q","(")
        # OCR often renders '(2)' as '(21', '(l)' or 'l2l'. Interpret structure only.
        n=label_number(token)
        if n is not None:
            return "paragraph",n
    m=LETTER.fullmatch(s)
    if m:
        return "letter", m.group(1).lower()
    m=NUMBER.fullmatch(s)
    if m:
        n=structural_number(m.group(1))
        if n is not None:
            return "item" if law=="UU-1-2026" and roman=="VII" else "number",n
    return None

def build(law, pages, normative, amendments):
    exclusions = excluded_layout(pages)
    units, review_pages, issues = [], [], []
    context = {}
    labels = {}
    body = []
    section = "front_matter"
    dispositions = Counter()
    page_account = {p["pdf_page"]:Counter() for p in pages}
    seen = Counter()
    article_events = []
    amendment_events = []

    def account(line, kind):
        page_account[line[0]][kind] += 1
        dispositions[kind] += 1

    def flush():
        nonlocal body
        retained = [line for line in body if line[2].strip()]
        if not retained:
            body=[]
            return
        text = "\n".join(s for _,_,s in retained).strip()
        path = ":".join(f"{dict(article='pasal', paragraph='ayat', letter='huruf', roman='pasal', number='angka').get(k,k)}-{v}" for k,v in context.items())
        uid=f"{law}:penjelasan:{'umum' if section=='general' else path or 'unmapped'}"
        seen[uid]+=1
        if seen[uid]>1:
            uid+=f":fragment-{seen[uid]}"
        scope = "kuhp" if law=="UU-1-2023" or context.get("roman")=="VII" else "other_provisions"
        article=context.get("article")
        parent=None
        target=None
        mapping="general" if section=="general" else "needs_review"
        candidate_parent=None
        if section!="general" and law=="UU-1-2023" and article:
            base=f"{law}:pasal-{article}"
            target=base
            if context.get("paragraph") is not None:
                target+=f":ayat-{context['paragraph']}"
            if context.get("letter"):
                target+=f":huruf-{context['letter']}"
            if target in normative and "number" not in context:
                parent=target; mapping="candidate_mapped"
            else:
                candidate_parent=base if base in normative else None
        elif section!="general" and law=="UU-1-2026" and context.get("roman")=="VII":
            item=context.get("item")
            amendment=f"{law}:pasal-vii:item-{item}"
            if item and amendment in amendments:
                parent=amendment
                mapping="amendment_context_only"
            if article:
                target=f"UU-1-2023:pasal-{article}"
                if context.get("paragraph") is not None:
                    target+=f":ayat-{context['paragraph']}"
                if context.get("letter"):
                    target+=f":huruf-{context['letter']}"
                candidate_parent=target if target in normative else None
        elif section!="general":
            mapping="outside_kuhp"
        pages_used=[p for p,_,_ in retained]
        record={"unit_id":uid,"unit_type":"penjelasan","explanation_type":"umum" if section=="general" else "pasal_demi_pasal",
            **provenance(law,pages_used), "parent_id":parent,"candidate_target_id":candidate_parent,
            "target_ref":target, "target_status":"existing_candidate" if target in normative else ("unresolved_source_anchor" if target else "not_applicable"),"scope":scope if section!="general" else "general",
            "context":dict(context),"heading_refs":dict(labels),"text":text, "source_spans":spans(retained),
            "mapping_status":mapping,"review_status":"needs_review"}
        units.append(record)
        if mapping=="needs_review":
            issues.append({"review_id":"mapping:"+uid,"review_type":"explanation_mapping","unit_id":uid,
                **provenance(law,pages_used),"review_status":"needs_review","target_ref":target,"reason":"Exact normative anchor not established; retain candidate without asserted parent."})
        body=[]

    for page in pages:
        lines=page_lines([page])
        nonempty=[i for i,(_,_,s) in enumerate(lines) if s.strip()]
        for i,line in enumerate(lines):
            p,n,s=line
            s=s.strip()
            if not s:
                continue
            if re.fullmatch(r"I[. ]+UMUM",s,re.I):
                flush(); context.clear(); labels.clear(); section="general"; account(line,"section_heading"); continue
            if NUMBERED.fullmatch(s) or re.fullmatch(r"\[\.\s*PASALDEMIPASAL",s,re.I):
                flush();context.clear();labels.clear();section="articles";account(line,"section_heading");continue
            if (p,n) in exclusions:
                account(line,exclusions[p,n]);continue
            if section=="front_matter":
                account(line,"document_front_matter");continue
            # The scan's running emblem is often OCR garbage. Exclude only very short
            # leading lines before an evident page-number/header, not text headings.
            if i in nonempty[:2] and not heading(s,law,context.get("roman")) and len(s)<35 and not re.search(r"[a-z]{3}",s):
                following=[lines[j][2].strip() for j in nonempty[:4] if j>i]
                if any(re.search(r"INDONESIA|^[-–]?\s*[0-9OIlT]+\s*[-–]?$",x,re.I) for x in following):
                    account(line,"running_header_candidate");continue
            if section=="articles":
                found=heading(s,law,context.get("roman"))
                if found:
                    key,value=found
                    flush()
                    levels=["roman","item","article","paragraph","letter","number"]
                    # Nested Angka under Pasal II is a subunit, not Pasal VII item.
                    for k in levels[levels.index(key)+1:]:
                        context.pop(k,None);labels.pop(k,None)
                    context[key]=value
                    labels[key]={"raw":s,"pdf_page":p,"line":n}
                    if key=="article":
                        article_events.append((p,value))
                    if key=="item":
                        amendment_events.append((p,value))
                    account(line,"unit_heading")
                    continue
            body.append(line);account(line,"content")
    flush()
    for page in pages:
        p=page["pdf_page"]
        count=sum(1 for s in page["raw_text"].splitlines() if s.strip())
        if sum(page_account[p].values())!=count:
            raise ValueError(f"Unaccounted lines: {law}:{p}")
        review_pages.append({"review_id":f"explanation-page:{law}:{p}","review_type":"explanation_page",
            "unit_id":f"{law}:penjelasan-page-{p}",**provenance(law,[p]),"review_status":"needs_review",
            "line_dispositions":dict(page_account[p]),"nonempty_lines":count,
            "reason":"Structural parsing complete; content and heading visual verification pending."})
    return units,review_pages,issues,article_events,amendment_events

def main():
    check_source()
    normative={u["unit_id"]:u for u in read_jsonl("data/curated/normative_units.jsonl")}
    amendments={u["unit_id"]:u for u in read_jsonl("data/candidates/uu_2026_kuhp_amendment_items.jsonl")}
    result=[]; reviews=[]; issues=[]
    visual={f["unit_id"]:f for f in read_jsonl("audit/visual_findings.jsonl") if f["review_type"]=="explanation"}
    for law in ["UU-1-2023","UU-1-2026"]:
        pages=[p for p in read_jsonl(f"data/pages/{law}.jsonl") if p["section"]=="penjelasan"]
        rows,page_reviews,unmapped,article_events,amendment_events=build(law,pages,normative,amendments)
        for row in rows:
            evidence=visual.get(row["unit_id"])
            if evidence:
                if evidence["source_sha256"]!=row["source_sha256"] or evidence["text"]!=row["text"] or evidence["pdf_pages"]!=row["pdf_pages"]:
                    raise ValueError("Explanation visual finding differs from parsed source; adjudicate before promotion")
                row["review_status"]="verified_source"
                reviews.append({"review_id":"explanation-visual:"+row["unit_id"],**evidence})
        result.extend(rows);reviews.extend(page_reviews);issues.extend(unmapped)
        if law=="UU-1-2023":
            print("2023 explanation article headings",len(article_events),"missing",sorted(set(map(str,range(1,625)))-{v for p,v in article_events}))
        else:
            print("2026 VII item headings",len(amendment_events),"missing",sorted(set(range(1,56))-{v for p,v in amendment_events}))
        print(law,len(rows),Counter(x["mapping_status"] for x in rows), "pages",len(pages))
    write_jsonl("data/curated/explanations.jsonl",result)
    old=[r for r in read_jsonl("audit/reviews.jsonl") if not r["review_type"].startswith("explanation_")]
    heading_findings=[f for f in read_jsonl("audit/visual_findings.jsonl") if f["review_type"]=="explanation_heading"]
    write_jsonl("audit/reviews.jsonl",old+reviews+issues+heading_findings)
    other_corrections=[c for c in read_jsonl("audit/corrections.jsonl") if c.get("correction_type")!="explanation_heading"]
    write_jsonl("audit/corrections.jsonl",other_corrections+[
        {**finding,"correction_type":"explanation_heading","correction_id":"correction:"+finding["review_id"]} for finding in heading_findings])
    old_q=[r for r in read_jsonl("audit/quarantine.jsonl") if r["review_type"]!="explanation_mapping"]
    write_jsonl("audit/quarantine.jsonl",old_q+[{**issue,"review_status":"quarantined"} for issue in issues])

if __name__=="__main__":
    main()
