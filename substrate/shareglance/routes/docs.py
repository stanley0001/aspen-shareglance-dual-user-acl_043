from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException

from shareglance.auth import current_user
from shareglance.models import Doc, User, doc_store, recent_index, user_store
from shareglance.schemas import DocCreate, DocEdit, DocView, ShareRequest


router = APIRouter(prefix="/docs", tags=["docs"])


def _view(d: Doc) -> DocView:
    return DocView(
        doc_id=d.doc_id,
        title=d.title,
        body=d.body,
        owner_id=d.owner_id,
        shared_with=list(d.shared_with),
    )


def _can_read(d: Doc, caller: User) -> bool:
    return d.owner_id == caller.user_id or caller.user_id in d.shared_with


def _is_owner(d: Doc, caller: User) -> bool:
    return d.owner_id == caller.user_id


@router.get("/{doc_id}", response_model=DocView)
def get_doc(doc_id: str, caller: User = Depends(current_user)) -> DocView:
    doc = doc_store.get(doc_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="not found")
    if not _can_read(doc, caller):
        raise HTTPException(status_code=403, detail="forbidden")
    recent_index.touch(caller.user_id, doc_id)
    return _view(doc)


@router.post("", response_model=DocView, status_code=201)
def create_doc(payload: DocCreate, caller: User = Depends(current_user)) -> DocView:
    d = Doc(
        doc_id=doc_store.next_id(),
        title=payload.title,
        body=payload.body,
        owner_id=caller.user_id,
        shared_with=[],
    )
    doc_store.add(d)
    recent_index.touch(caller.user_id, d.doc_id)
    return _view(d)


@router.patch("/{doc_id}", response_model=DocView)
def edit_doc(doc_id: str, payload: DocEdit, caller: User = Depends(current_user)) -> DocView:
    doc = doc_store.get(doc_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="not found")
    if not _is_owner(doc, caller):
        raise HTTPException(status_code=403, detail="only owner can edit")
    if payload.title is not None:
        doc.title = payload.title
    if payload.body is not None:
        doc.body = payload.body
    return _view(doc)


@router.post("/{doc_id}/share", response_model=DocView)
def share_doc(doc_id: str, payload: ShareRequest, caller: User = Depends(current_user)) -> DocView:
    doc = doc_store.get(doc_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="not found")
    if not _is_owner(doc, caller):
        raise HTTPException(status_code=403, detail="only owner can share")
    target = user_store.by_id(payload.user_id)
    if target is None:
        raise HTTPException(status_code=400, detail="unknown user_id")
    if target.user_id == doc.owner_id:
        raise HTTPException(status_code=409, detail="owner cannot also be in shared_with")
    if target.user_id not in doc.shared_with:
        doc.shared_with.append(target.user_id)
    recent_index.touch(target.user_id, doc_id)
    return _view(doc)


@router.delete("/{doc_id}/share/{user_id}", response_model=DocView)
def revoke_share(doc_id: str, user_id: str, caller: User = Depends(current_user)) -> DocView:
    doc = doc_store.get(doc_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="not found")
    if not _is_owner(doc, caller):
        raise HTTPException(status_code=403, detail="only owner can unshare")
    if user_id in doc.shared_with:
        doc.shared_with.remove(user_id)
    return _view(doc)
