"""Compare every article against independent image OCR; disagreements are diagnostics, never corrections."""
from collections import Counter
from difflib import SequenceMatcher
from statistics import median
from curation_common import *

def spatial_text(row):
    words=row.get("words")
    if not words:
        return row["raw_text"]
    ordered=sorted(words,key=lambda w:(w["y"]+w["h"]/2,w["x"]))
    tolerance=max(2,median(w["h"] for w in ordered)*0.48)
    lines=[]
    for word in ordered:
        y=word["y"]+word["h"]/2
        if not lines or abs(y-lines[-1][0])>tolerance:
            lines.append((y,[word]))
        else:
            lines[-1][1].append(word)
    return "\n".join(" ".join(w["t"] for w in sorted(words,key=lambda w:w["x"])) for _,words in lines)

def raw_tokens(page):
    tokens=[]; lines=[]
    for i,line in enumerate(page["raw_text"].splitlines(),1):
        for token in line.split():
            tokens.append(token);lines.append(i)
    return tokens,lines

def compare(page,ocr):
    raw,line_numbers=raw_tokens(page)
    observed=spatial_text(ocr).split()
    matcher=SequenceMatcher(None,raw,observed,autojunk=False)
    changes=[]
    for tag,a,b,c,d in matcher.get_opcodes():
        if tag=="equal":
            continue
        if not raw:
            start=end=1
        else:
            start=line_numbers[min(a,len(raw)-1)]
            end=line_numbers[min(max(a,b-1),len(raw)-1)]
        before=" ".join(raw[a:b]); after=" ".join(observed[c:d])
        critical=bool(re.search(r"(?i)\d|\bRp\b|\b(?:tidak|bukan|kecuali|tanpa|ayat|pasal|huruf|kategori|atau|dan)\b",before+" "+after))
        changes.append({"pdf_page":page["pdf_page"],"line_start":start,"line_end":end,
                        "operation":tag,"primary_ocr":before,"secondary_ocr":after,
                        "priority":"critical_candidate" if critical else "normal"})
    return changes,round(matcher.ratio(),4)

def main():
    check_source()
    primary={(p["law_id"],p["pdf_page"]):p for law in ["UU-1-2023","UU-1-2026"]
             for p in read_jsonl(f"data/pages/{law}.jsonl")}
    secondary_rows=read_jsonl("audit/secondary_ocr_pages.jsonl")
    secondary={(p["law_id"],p["pdf_page"]):p for p in secondary_rows}
    if len(secondary_rows)!=len(secondary):
        raise ValueError("Duplicate secondary OCR page")
    expected={("UU-1-2023",p) for p in range(1,346)} | {("UU-1-2026",p) for p in range(52,72)}
    if secondary.keys()!=expected:
        raise ValueError(f"Secondary OCR coverage differs: {expected-secondary.keys()}")
    comparisons={}
    for key,ocr in secondary.items():
        page=primary[key]
        if not ocr["raw_text"].strip() or ocr["source_sha256"]!=page["source_sha256"]:
            raise ValueError(f"Invalid secondary OCR evidence {key}")
        comparisons[key]=compare(page,ocr)
    result=[]; quarantine=[]
    units=read_jsonl("data/curated/normative_units.jsonl")
    articles=[u for u in units if u["unit_type"]=="pasal"]
    for u in articles:
        found=[]
        for span in u["source_spans"]:
            key=(u["law_id"],span["pdf_page"])
            for change in comparisons[key][0]:
                if change["line_start"]<=span["line_end"] and span["line_start"]<=change["line_end"]:
                    found.append(change)
        # A change touching multiple adjacent source spans is still only one diagnostic.
        found=list({json.dumps(x,ensure_ascii=False):x for x in found}.values())
        record={"review_id":f"ocr:article:{u['article']:03}", "review_type":"ocr_crosscheck","unit_id":u["unit_id"],
                **provenance(u["law_id"],u["pdf_pages"]),"review_status":u["review_status"],
                "difference_count":len(found),"critical_candidate_count":sum(x["priority"]=="critical_candidate" for x in found),
                "differences":found,"method":"Primary PDF text versus spatially reconstructed Windows OCR en-US image scan; diagnostic only, no automatic correction."}
        result.append(record)
        if found and u["review_status"]!="verified_source":
            quarantine.append({"review_id":record["review_id"],"review_type":"ocr_crosscheck","unit_id":u["unit_id"],
                **provenance(u["law_id"],u["pdf_pages"]),"review_status":"quarantined",
                "reason":"Independent OCR disagreement; human/visual adjudication required. This is not proof either OCR is correct.",
                "difference_count":record["difference_count"],"critical_candidate_count":record["critical_candidate_count"]})
    for key,(changes,ratio) in comparisons.items():
        law,p=key
        if primary[key]["section"]!="penjelasan":
            continue
        result.append({"review_id":f"ocr:explanation-page:{law}:{p}","review_type":"ocr_crosscheck",
            "unit_id":f"{law}:penjelasan-page-{p}",**provenance(law,[p]),"review_status":"needs_review",
            "similarity":ratio,"difference_count":len(changes),"differences":changes,
            "method":"Primary PDF text versus spatially reconstructed Windows OCR en-US; diagnostic only."})
    write_jsonl("audit/ocr_crosscheck.jsonl",result)
    old=[r for r in read_jsonl("audit/quarantine.jsonl") if r["review_type"]!="ocr_crosscheck"]
    write_jsonl("audit/quarantine.jsonl",old+quarantine)
    print("crosschecks",len(result),"article discrepancies",sum(r["difference_count"]>0 for r in result[:624]),"unresolved article OCR quarantine records",len(quarantine))

if __name__=="__main__":
    main()
