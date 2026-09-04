from __future__ import annotations

from .common import RowLinkParser, fetch_text, relevance_score, source_error, utc_now_iso
from .normalizer import normalize_raw

FUTURE="https://cdb.illinois.gov/procurement/future-solicitations.html"
SOLICITATIONS="https://cdb.illinois.gov/procurement/solicitations.html"


def collect():
    status={"id":"cdb","name":"Illinois CDB","url":FUTURE,"checked_at":utc_now_iso(),"items":0,"state":"checking","message":""}
    out=[]
    try:
        html,_=fetch_text(FUTURE,timeout=14)
        parser=RowLinkParser();parser.feed(html)
        for i,row in enumerate(parser.rows):
            text=row["text"]
            if relevance_score(text)<1 or len(text)<25: continue
            out.append(normalize_raw({
                "id":f"CDB-FUTURE-{i}","title":text[:150],"buyer":"Illinois Capital Development Board",
                "organization":"Illinois Capital Development Board","level":"Illinois State","location":"Illinois",
                "description":text,"horizon":"EARLY","source_type":"Future Solicitation","source_name":"CDB Future Solicitations",
                "source_url":FUTURE,"source_live":True,"source_retrieved_at":utc_now_iso(),
            }))
        status.update(state="live",items=len(out),message=(f"Future-solicitations page reached; {len(out)} PSI-relevant rows found." if out else "CDB future-solicitations page reached; no PSI-relevant rows were exposed in the public HTML today."))
        return out,status
    except Exception as exc:
        status.update(state="error",message=source_error(exc))
        return [],status
