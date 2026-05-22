from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException

from shareglance.auth import current_user
from shareglance.models import User, doc_store, recent_index
from shareglance.schemas import DocSummary, DocView


router = APIRouter(prefix="/me", tags=["me"])


@router.get("/recent", response_model=List[DocSummary])
def my_recent(caller: User = Depends(current_user)) -> List[DocSummary]:
    out: List[DocSummary] = []
    for doc_id in recent_index.list(caller.user_id):
        doc = doc_store.get(doc_id)
        if doc is None:
            continue
        out.append(DocSummary(doc_id=doc.doc_id, title=doc.title, owner_id=doc.owner_id))
    return out


@router.get("/recent/{doc_id}", response_model=DocView)
def my_recent_doc(doc_id: str, caller: User = Depends(current_user)) -> DocView:
    if not recent_index.has(caller.user_id, doc_id):
        raise HTTPException(status_code=403, detail="not in recent")
    doc = doc_store.get(doc_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="not found")
    return DocView(
        doc_id=doc.doc_id,
        title=doc.title,
        body=doc.body,
        owner_id=doc.owner_id,
        shared_with=list(doc.shared_with),
    )
