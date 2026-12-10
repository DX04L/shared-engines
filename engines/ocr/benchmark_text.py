"""Local gold-text comparison. No OCR execution, no auto acceptance.
Input JSON: {"pages":[{"id":"p1","reference":"...","candidates":{"document-high":"...","text-high":"..."}}]}.
All paths are relative to the manifest. Keep all gold/reference/candidate data private.
"""
import argparse
import json
import unicodedata
from pathlib import Path

def compact(text):
    # Ignore layout whitespace only; never convert traditional/simplified or symbols.
    return "".join(c for c in unicodedata.normalize("NFC",text) if not c.isspace())

def category(c):
    cp=ord(c)
    if 0x3100<=cp<=0x312F or 0x31A0<=cp<=0x31BF or c in "ˊˇˋ˙ˉ":
        return "zhuyin"
    if 0x3400<=cp<=0x9FFF or 0x20000<=cp<=0x323AF or 0xF900<=cp<=0xFAFF:
        return "han"
    if c.isdecimal() or c in "+＋-−－×÷＝=<>＜＞≤≥≠±∕/／.．%％√":
        return "math"
    return "other"

def compare(reference,candidate):
    a,b=compact(reference),compact(candidate)
    if not a:
        raise ValueError("Gold reference is empty")
    if len(a)*len(b)>10_000_000:
        raise ValueError("Page too large for alignment; split into gold regions")
    # Deterministic minimum-edit alignment, stable preference diagonal/delete/insert.
    dp=[list(range(len(b)+1))]
    for i,x in enumerate(a,1):
        row=[i]; prev=dp[-1]
        for j,y in enumerate(b,1):
            row.append(min(prev[j-1]+(x!=y),prev[j]+1,row[-1]+1))
        dp.append(row)
    counts={k:{"reference":0,"substitutions":0,"deletions":0,"insertions":0}
            for k in ("han","zhuyin","math","other")}
    for x in a: counts[category(x)]["reference"]+=1
    i,j=len(a),len(b)
    while i or j:
        if i and j and dp[i][j]==dp[i-1][j-1]+(a[i-1]!=b[j-1]):
            if a[i-1]!=b[j-1]: counts[category(a[i-1])]["substitutions"]+=1
            i-=1;j-=1
        elif i and dp[i][j]==dp[i-1][j]+1:
            counts[category(a[i-1])]["deletions"]+=1;i-=1
        else:
            counts[category(b[j-1])]["insertions"]+=1;j-=1
    for c in counts.values():
        c["errorRate"]=(c["substitutions"]+c["deletions"]+c["insertions"])/c["reference"] if c["reference"] else None
    return {"referenceChars":len(a),"editDistance":dp[-1][-1],"cer":dp[-1][-1]/len(a),
            "categories":counts,"exact":a==b}

def evaluate(path):
    path=Path(path).resolve(strict=True)
    base=path.parent
    def read(rel):
        if not isinstance(rel,str) or Path(rel).is_absolute():
            raise ValueError("Use relative local file paths")
        f=(base/rel).resolve(strict=True)
        if not f.is_relative_to(base): raise ValueError("Path escapes private benchmark directory")
        return f.read_text(encoding="utf-8")
    spec=json.loads(path.read_text(encoding="utf-8"))
    if not spec["pages"]: raise ValueError("No gold pages")
    rows=[];seen=set();profiles=None
    for p in spec["pages"]:
        if p["id"] in seen: raise ValueError("Duplicate gold page")
        seen.add(p["id"])
        keys=set(p["candidates"])
        if not keys or (profiles is not None and keys!=profiles):
            raise ValueError("All models must cover the same gold pages")
        profiles=keys
        ref=read(p["reference"])
        for name,rel in p["candidates"].items():
            rows.append({"page":p["id"],"profile":name,**compare(ref,read(rel))})
    totals={}
    for name in sorted(profiles):
        rr=[r for r in rows if r["profile"]==name]
        chars=sum(r["referenceChars"] for r in rr);edits=sum(r["editDistance"] for r in rr)
        cat={}
        for k in rr[0]["categories"]:
            c={f:sum(r["categories"][k][f] for r in rr) for f in ("reference","substitutions","deletions","insertions")}
            c["errorRate"]=(c["substitutions"]+c["deletions"]+c["insertions"])/c["reference"] if c["reference"] else None
            cat[k]=c
        totals[name]={"pages":len(rr),"referenceChars":chars,"editDistance":edits,"cer":edits/chars,"categories":cat}
    return {"schema":"ocr-gold-text-metrics-v1","verified":False,"requiresAiReview":True,
            "limitations":["No geometry, handwriting classification, question/answer or semantic validation.",
                           "Category substitution charged to reference character; insertions to candidate category.",
                           "A category with no reference characters has null rate, not zero."],
            "profiles":totals,"pages":rows}

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("manifest",nargs="?")
    ap.add_argument("--test",action="store_true")
    a=ap.parse_args()
    if a.test:
        assert compare("學 習 ㄅ 3＋4","學習ㄅ3＋4")["cer"]==0
        assert compare("學","学")["categories"]["han"]["substitutions"]==1
        assert compare("ㄅˊ","ㄅˇ")["categories"]["zhuyin"]["substitutions"]==1
        assert compare("3＋4","3－4")["categories"]["math"]["substitutions"]==1
        assert compare("甲","甲ㄅ")["categories"]["zhuyin"]["insertions"]==1
        assert compare("甲","")["cer"]==1
        print("6 text-metric tests passed")
    elif a.manifest:
        print(json.dumps(evaluate(a.manifest),ensure_ascii=False,indent=2))
    else:
        ap.error("manifest or --test required")
