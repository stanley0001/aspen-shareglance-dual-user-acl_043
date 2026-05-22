from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class User:
    user_id: str
    username: str
    password: str


@dataclass
class Doc:
    doc_id: str
    title: str
    body: str
    owner_id: str
    shared_with: List[str] = field(default_factory=list)


class UserStore:
    def __init__(self) -> None:
        self._by_username: Dict[str, User] = {}
        self._by_id: Dict[str, User] = {}

    def add(self, user: User) -> None:
        self._by_username[user.username] = user
        self._by_id[user.user_id] = user

    def by_username(self, u: str) -> Optional[User]:
        return self._by_username.get(u)

    def by_id(self, uid: str) -> Optional[User]:
        return self._by_id.get(uid)


class DocStore:
    def __init__(self) -> None:
        self._by_id: Dict[str, Doc] = {}
        self._counter = 0

    def next_id(self) -> str:
        self._counter += 1
        return f"d_{self._counter:04d}"

    def add(self, doc: Doc) -> None:
        self._by_id[doc.doc_id] = doc

    def get(self, doc_id: str) -> Optional[Doc]:
        return self._by_id.get(doc_id)

    def by_owner(self, user_id: str) -> List[Doc]:
        return [d for d in self._by_id.values() if d.owner_id == user_id]


class RecentIndex:
    """Per-user list of docs they have seen lately, for the home dashboard."""

    def __init__(self) -> None:
        self._by_user: Dict[str, List[str]] = {}

    def touch(self, user_id: str, doc_id: str) -> None:
        bucket = self._by_user.setdefault(user_id, [])
        if doc_id in bucket:
            bucket.remove(doc_id)
        bucket.insert(0, doc_id)
        if len(bucket) > 50:
            del bucket[50:]

    def list(self, user_id: str) -> List[str]:
        return list(self._by_user.get(user_id, []))

    def has(self, user_id: str, doc_id: str) -> bool:
        return doc_id in self._by_user.get(user_id, [])


user_store = UserStore()
doc_store = DocStore()
recent_index = RecentIndex()


def seed() -> None:
    user_store.add(User(user_id="u_alice", username="alice", password="alice123"))
    user_store.add(User(user_id="u_bob", username="bob", password="bob123"))
    user_store.add(User(user_id="u_carol", username="carol", password="carol123"))

    d1 = Doc(
        doc_id="d_0001",
        title="Q3 plan",
        body="Headcount, milestones, and dependencies for Q3.",
        owner_id="u_alice",
        shared_with=["u_bob"],
    )
    d2 = Doc(
        doc_id="d_0002",
        title="Alice notes",
        body="Private notes.",
        owner_id="u_alice",
        shared_with=[],
    )
    d3 = Doc(
        doc_id="d_0003",
        title="Carol journal",
        body="Carol's running log.",
        owner_id="u_carol",
        shared_with=[],
    )
    doc_store.add(d1)
    doc_store.add(d2)
    doc_store.add(d3)
    recent_index.touch("u_alice", "d_0001")
    recent_index.touch("u_alice", "d_0002")
    recent_index.touch("u_bob", "d_0001")
    recent_index.touch("u_carol", "d_0003")


seed()
