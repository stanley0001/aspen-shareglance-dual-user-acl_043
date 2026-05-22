from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    token: str
    user_id: str


class DocCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=0, max_length=10_000)


class DocView(BaseModel):
    doc_id: str
    title: str
    body: str
    owner_id: str
    shared_with: List[str]


class DocSummary(BaseModel):
    doc_id: str
    title: str
    owner_id: str


class ShareRequest(BaseModel):
    user_id: str


class DocEdit(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    body: Optional[str] = Field(default=None, min_length=0, max_length=10_000)
