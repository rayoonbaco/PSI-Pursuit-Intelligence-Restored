from __future__ import annotations

from .common import fetch_text, source_error, utc_now_iso

HOME="https://www.procure.stateuniv.state.il.us/"
UPCOMING="https://www.procure.stateuniv.state.il.us/npo.cfm"


def collect():
    status={"id":"higher_ed","name":"Illinois Higher Ed Bulletin","url":HOME,"checked_at":utc_now_iso(),"items":0,"state":"checking","message":""}
    try:
        html,_=fetch_text(UPCOMING,timeout=14)
        low=html.lower()
        if "currently no items on the list" in low:
            status.update(state="live",message="Public upcoming-opportunities lane reached; it currently reports no items.")
        else:
            status.update(state="live",message="Public upcoming-opportunities lane reached; detailed search adapter is the next source-specific refinement.")
        return [],status
    except Exception as exc:
        status.update(state="error",message=source_error(exc))
        return [],status
