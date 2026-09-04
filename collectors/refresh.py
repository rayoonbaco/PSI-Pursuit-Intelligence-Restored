from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed

from . import bidbuy, cdb, chicago, higher_ed, sam_gov

COLLECTORS=(sam_gov.collect,bidbuy.collect,cdb.collect,higher_ed.collect,chicago.collect)


def refresh_all():
    opportunities=[];statuses=[]
    with ThreadPoolExecutor(max_workers=len(COLLECTORS)) as pool:
        futures={pool.submit(fn):fn for fn in COLLECTORS}
        for future in as_completed(futures):
            fn=futures[future]
            try:
                items,status=future.result()
            except Exception as exc:
                items=[];status={"id":fn.__module__.split('.')[-1],"name":fn.__module__.split('.')[-1],"state":"error","items":0,"message":str(exc)}
            opportunities.extend(items);statuses.append(status)
    return opportunities,sorted(statuses,key=lambda x:x.get("name",""))
