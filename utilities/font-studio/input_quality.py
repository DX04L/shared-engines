"""Conservative grouping and OCR gate for clean horizontal Chinese samples."""
import re
import numpy as np

CJK = re.compile(r'[\u3400-\u9fff]')

def runs(v):
    a=np.flatnonzero(np.diff(np.r_[False,v,False].astype(int)))
    return list(zip(a[::2],a[1::2]))

def group_by_count(mask, expected):
    """Return crop candidates only if inter-character gaps are clearly separated.

    Never cut an ink-connected region; no claim of arbitrary layout recognition.
    """
    rows=[]; gaps=[]
    for y,z in runs(mask.sum(1)>1):
        if z-y<4: continue
        line=mask[y:z]; cols=runs(line.sum(0)>0)
        if not cols: continue
        rid=len(rows); rows.append((line,cols))
        for i in range(len(cols)-1):
            gaps.append(((cols[i+1][0]-cols[i][1])/max(1,z-y),rid,i))
    needed=expected-len(rows)
    if not rows or not 0<=needed<=len(gaps): return None
    gaps.sort(reverse=True)
    if needed:
        weakest=gaps[needed-1][0]
        strongest_unused=gaps[needed][0] if needed<len(gaps) else 0.
        if weakest<.10 or (strongest_unused and weakest<1.6*strongest_unused): return None
    elif gaps and gaps[0][0]>.20: return None
    cuts={(r,i) for _,r,i in gaps[:needed]}
    crops=[]
    for r,(line,cols) in enumerate(rows):
        start=cols[0][0]
        for i,(_,end) in enumerate(cols):
            if i==len(cols)-1 or (r,i) in cuts:
                crop=line[:,start:end]
                if crop.sum()<8 or crop.shape[1]>2.0*line.shape[0]: return None
                crops.append(crop)
                if i+1<len(cols): start=cols[i+1][0]
    return crops if len(crops)==expected else None

def check_ocr(data, min_confidence=80):
    """Use word-level confidence as a reject gate, not proof of correct labels."""
    tokens=[]; confidence=[]
    for token,raw in zip(data['text'],data['conf']):
        chars=''.join(CJK.findall(token))
        if not chars: continue
        try: c=float(raw)
        except (TypeError,ValueError): c=-1
        tokens.append(chars); confidence.append(c)
    text=''.join(tokens)
    if not text or min(confidence)<min_confidence:
        raise ValueError(f'OCR needs confirmation: {text or "(no Chinese text found)"}. Enter the correct text in the transcription field and retry.')
    return text,min(confidence)

def read_ocr(im):
    import pytesseract
    data=pytesseract.image_to_data(im,lang='chi_tra',config='--psm 6',output_type=pytesseract.Output.DICT)
    return check_ocr(data)
