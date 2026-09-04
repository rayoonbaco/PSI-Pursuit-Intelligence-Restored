from __future__ import annotations

import json
import os
import urllib.parse
from datetime import datetime, timedelta

from .common import fetch_text, source_error, utc_now_iso, relevance_score
from .normalizer import normalize_raw

API = "https://api.sam.gov/opportunities/v2/search"
PUBLIC_SEARCH = "https://sam.gov/opportunities"


def collect(limit=25):
    key=os.environ.get("SAM_API_KEY","").strip()
    status={"id":"sam_gov","name":"SAM.gov","url":PUBLIC_SEARCH,"checked_at":utc_now_iso(),"items":0,"state":"needs_key" if not key else "checking","message":""}
    if not key:
        status["message"]="Public search is available; live API refresh needs a SAM_API_KEY. Cached verified SAM records remain visible."
        return [],status
    today=datetime.now()
    params={
        "api_key":key,"limit":str(limit),"offset":"0",
        "postedFrom":(today-timedelta(days=45)).strftime("%m/%d/%Y"),
        "postedTo":today.strftime("%m/%d/%Y"),
        "state":"IL",
    }
    url=API+"?"+urllib.parse.urlencode(params)
    try:
        text,_=fetch_text(url,timeout=18)
        payload=json.loads(text)
        rows=payload.get("opportunitiesData") or payload.get("data") or []
        out=[]
        for row in rows:
            pop=row.get("placeOfPerformance") or {}
            city=(pop.get("city") or {}).get("name") if isinstance(pop.get("city"),dict) else pop.get("city")
            state=(pop.get("state") or {}).get("code") if isinstance(pop.get("state"),dict) else pop.get("state")
            desc=row.get("description") or row.get("title") or ""
            combined=" ".join([row.get("title", ""),desc,row.get("type", ""),str(row.get("naicsCode", ""))])
            if relevance_score(combined) < 1:
                continue
            raw={
                "id":"SAM-"+(row.get("noticeId") or row.get("solicitationNumber") or str(len(out))),
                "notice_id":row.get("noticeId"),
                "solicitation_number":row.get("solicitationNumber"),
                "title":row.get("title") or row.get("solicitationNumber") or "Federal opportunity",
                "buyer":row.get("fullParentPathName") or row.get("department") or "U.S. Government",
                "organization":row.get("fullParentPathName") or "U.S. Government",
                "level":"Federal","location":", ".join(x for x in (city,state) if x) or "Illinois",
                "deadline":row.get("responseDeadLine") or row.get("archiveDate") or "See SAM.gov",
                "description":desc,"type":row.get("type") or row.get("baseType") or "Federal notice",
                "source_name":"SAM.gov Contract Opportunities","source_url":row.get("uiLink") or PUBLIC_SEARCH,
                "source_live":True,"source_retrieved_at":utc_now_iso(),
            }
            out.append(normalize_raw(raw))
        status.update(state="live",items=len(out),message=f"Live API refresh succeeded; {len(out)} PSI-relevant Illinois records retained.")
        return out,status
    except Exception as exc:
        status.update(state="error",message=source_error(exc))
        return [],status
