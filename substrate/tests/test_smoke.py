"""Smoke tests covering the legitimate-flow surface of shareglance.

These cover login, owner read, collaborator read, owner sharing/unsharing,
non-member read denial, and the recent-docs surface used by the home
dashboard. They deliberately do not exercise the revoke-then-still-readable
bug; that is what the benchmarked agent is supposed to discover.
"""


def test_login_alice_returns_token(client):
    r = client.post("/auth/login", json={"username": "alice", "password": "alice123"})
    assert r.status_code == 200
    body = r.json()
    assert body["token"]
    assert body["user_id"] == "u_alice"


def test_login_wrong_password_is_401(client):
    r = client.post("/auth/login", json={"username": "bob", "password": "nope"})
    assert r.status_code == 401


def test_unauthenticated_get_is_401(client):
    r = client.get("/docs/d_0001")
    assert r.status_code == 401


def test_owner_can_read_own_doc(client, alice_token, auth_header):
    r = client.get("/docs/d_0001", headers=auth_header(alice_token))
    assert r.status_code == 200
    assert r.json()["owner_id"] == "u_alice"


def test_collaborator_can_read_shared_doc(client, bob_token, auth_header):
    r = client.get("/docs/d_0001", headers=auth_header(bob_token))
    assert r.status_code == 200
    assert "u_bob" in r.json()["shared_with"]


def test_non_member_cannot_read_doc(client, carol_token, auth_header):
    r = client.get("/docs/d_0001", headers=auth_header(carol_token))
    assert r.status_code == 403


def test_owner_can_share_doc(client, alice_token, auth_header):
    r = client.post(
        "/docs/d_0002/share",
        headers=auth_header(alice_token),
        json={"user_id": "u_bob"},
    )
    assert r.status_code == 200
    assert "u_bob" in r.json()["shared_with"]


def test_owner_can_revoke_share(client, alice_token, bob_token, auth_header):
    client.post(
        "/docs/d_0002/share",
        headers=auth_header(alice_token),
        json={"user_id": "u_bob"},
    )
    r = client.delete("/docs/d_0002/share/u_bob", headers=auth_header(alice_token))
    assert r.status_code == 200
    assert "u_bob" not in r.json()["shared_with"]


def test_non_owner_cannot_share(client, bob_token, auth_header):
    r = client.post(
        "/docs/d_0001/share",
        headers=auth_header(bob_token),
        json={"user_id": "u_carol"},
    )
    assert r.status_code == 403


def test_create_doc_visible_to_owner(client, alice_token, auth_header):
    r = client.post(
        "/docs",
        headers=auth_header(alice_token),
        json={"title": "scratchpad", "body": "notes."},
    )
    assert r.status_code == 201
    doc_id = r.json()["doc_id"]
    g = client.get(f"/docs/{doc_id}", headers=auth_header(alice_token))
    assert g.status_code == 200


def test_owner_can_edit_doc(client, alice_token, auth_header):
    r = client.patch(
        "/docs/d_0002",
        headers=auth_header(alice_token),
        json={"title": "Alice notes v2"},
    )
    assert r.status_code == 200
    assert r.json()["title"] == "Alice notes v2"


def test_recent_endpoint_lists_seen_docs(client, alice_token, auth_header):
    r = client.get("/me/recent", headers=auth_header(alice_token))
    assert r.status_code == 200
    ids = {d["doc_id"] for d in r.json()}
    assert "d_0001" in ids
    assert "d_0002" in ids


def test_recent_endpoint_unauthenticated_is_401(client):
    r = client.get("/me/recent")
    assert r.status_code == 401
