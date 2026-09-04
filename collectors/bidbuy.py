from __future__ import annotations

import re

from .common import RowLinkParser, absolute, clean_text, fetch_text, html_to_text, relevance_score, source_error, utc_now_iso
from .normalizer import normalize_raw

OPEN_BIDS="https://www.bidbuy.illinois.gov/bso/view/search/external/advancedSearchBid.xhtml?openBids=true"
BASE="https://www.bidbuy.illinois.gov"


def _field(text,label,next_labels):
    tail="|".join(re.escape(x) for x in next_labels)
    m=re.search(re.escape(label)+r"\s*:?\s*(.*?)(?=\s+(?:"+tail+r")\s*:|$)",text,re.I)
    return clean_text(m.group(1)) if m else ""


def parse_detail(text,url,doc_id):
    text=html_to_text(text)
    title_match=re.search(r"Description:\s*(.*?)\s+Bid Opening Date:",text,re.I|re.S)
    bid_match=re.search(r"Bid Number:\s*([^\s]+)",text,re.I)
    org_match=re.search(r"Organization:\s*(.*?)\s+Department:",text,re.I|re.S)
    date_match=re.search(r"Bid Opening Date:\s*(.*?)\s+Purchaser:",text,re.I|re.S)
    desc_match=re.search(r"Bulletin Desc:\s*(.*?)(?:\s+Ship-to Address:|\s+File Attachments:|\s+Form Attachments:)",text,re.I|re.S)
    type_match=re.search(r"Type Code:\s*(.*?)\s+Allow Electronic Quote:",text,re.I|re.S)
    title=clean_text(title_match.group(1)) if title_match else doc_id
    desc=clean_text(desc_match.group(1)) if desc_match else clean_text(text)[:1500]
    combined=f"{title} {desc} {clean_text(text)[:3500]}"
    if relevance_score(combined)<1:
        return None
    raw={
        "id":"BIDBUY-"+(bid_match.group(1) if bid_match else doc_id),
        "solicitation_number":bid_match.group(1) if bid_match else doc_id,
        "title":title,"buyer":clean_text(org_match.group(1)) if org_match else "State of Illinois",
        "organization":clean_text(org_match.group(1)) if org_match else "State of Illinois",
        "level":"Illinois State","location":"Illinois","deadline":clean_text(date_match.group(1)) if date_match else "See BidBuy",
        "description":desc,"type":clean_text(type_match.group(1)) if type_match else "BidBuy notice",
        "source_name":"Illinois BidBuy","source_url":url,"source_live":True,"source_retrieved_at":utc_now_iso(),
    }
    return normalize_raw(raw)


def collect(max_details=12):
    status={"id":"bidbuy","name":"Illinois BidBuy","url":OPEN_BIDS,"checked_at":utc_now_iso(),"items":0,"state":"checking","message":""}
    try:
        html,final=fetch_text(OPEN_BIDS,timeout=16)
        parser=RowLinkParser();parser.feed(html)
        candidates=[]
        for row in parser.rows:
            relevant=relevance_score(row["text"])
            for href in row["links"]:
                if "bidDetail.sda" in href and "docId=" in href and relevant>=1:
                    full=absolute(final,href)
                    doc=re.search(r"docId=([^&]+)",full,re.I)
                    if doc:
                        candidates.append((relevant,doc.group(1),full,row["text"]))
        candidates=sorted({c[1]:c for c in candidates}.values(),reverse=True)[:max_details]
        out=[]
        for _,doc_id,url,_rowtext in candidates:
            try:
                detail,_=fetch_text(url,timeout=10)
                item=parse_detail(detail,url,doc_id)
                if item: out.append(item)
            except Exception:
                continue
        status.update(state="live",items=len(out),message=f"Public open-bid page reached; {len(out)} PSI-relevant records normalized.")
        return out,status
    except Exception as exc:
        status.update(state="error",message=source_error(exc))
        return [],status
