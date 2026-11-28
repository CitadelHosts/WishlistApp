import os

os.environ.setdefault(
    "DATABASE_URL", "postgresql+psycopg://wishlist:wishlist@localhost:5432/wishlist_test"
)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.db import Base, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.security import throttle  # noqa: E402


@pytest.fixture()
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    throttle.reset()
    with TestClient(app) as c:
        yield c


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def setup_admin(client):
    r = client.post("/api/setup", json={"username": "Santa", "password": "hohoho123"})
    assert r.status_code == 200, r.text
    return r.json()["token"]


def make_group(client, admin, name="Family"):
    r = client.post("/api/admin/groups", json={"name": name}, headers=auth(admin))
    assert r.status_code == 201, r.text
    return r.json()


def register(client, code, name, pin="1234"):
    r = client.post(f"/api/join/{code}/register", json={"name": name, "pin": pin})
    assert r.status_code == 200, r.text
    return r.json()


def test_setup_only_once(client):
    assert client.get("/api/setup/status").json() == {"needs_setup": True}
    setup_admin(client)
    assert client.get("/api/setup/status").json() == {"needs_setup": False}
    r = client.post("/api/setup", json={"username": "Grinch", "password": "stolen123"})
    assert r.status_code == 409


def test_admin_login_and_permissions(client):
    setup_admin(client)
    assert client.post("/api/auth/admin-login", json={"username": "santa", "password": "nope"}).status_code == 401
    r = client.post("/api/auth/admin-login", json={"username": "santa", "password": "hohoho123"})
    assert r.status_code == 200
    admin = r.json()["token"]
    group = make_group(client, admin)
    member = register(client, group["invite_code"], "Rudolph")["token"]
    assert client.get("/api/admin/groups", headers=auth(member)).status_code == 403
    assert client.get("/api/admin/groups").status_code == 401


def test_join_flow_and_pin_login(client):
    admin = setup_admin(client)
    group = make_group(client, admin)
    code = group["invite_code"]

    info = client.get(f"/api/join/{code}").json()
    assert info["group"]["name"] == "Family"
    assert client.get("/api/join/bogus").status_code == 404

    data = register(client, code, "Rudolph", "4321")
    assert data["user"]["name"] == "Rudolph"
    assert [g["name"] for g in data["groups"]] == ["Family"]

    # Duplicate names are rejected (case-insensitive)
    r = client.post(f"/api/join/{code}/register", json={"name": "rudolph", "pin": "1111"})
    assert r.status_code == 409
    # PIN must be digits
    r = client.post(f"/api/join/{code}/register", json={"name": "Dasher", "pin": "abcd"})
    assert r.status_code == 422

    assert client.post("/api/auth/login", json={"name": "rudolph", "pin": "0000"}).status_code == 401
    r = client.post("/api/auth/login", json={"name": "RUDOLPH", "pin": "4321"})
    assert r.status_code == 200
    token = r.json()["token"]
    assert client.get("/api/me", headers=auth(token)).json()["user"]["name"] == "Rudolph"

    # Existing user joins a second group with another link
    g2 = make_group(client, admin, "Friends")
    r = client.post(f"/api/join/{g2['invite_code']}", headers=auth(token))
    assert sorted(g["name"] for g in r.json()["groups"]) == ["Family", "Friends"]

    client.post("/api/auth/logout", headers=auth(token))
    assert client.get("/api/me", headers=auth(token)).status_code == 401


def test_pin_lockout(client):
    admin = setup_admin(client)
    group = make_group(client, admin)
    register(client, group["invite_code"], "Comet", "1234")
    for _ in range(5):
        assert client.post("/api/auth/login", json={"name": "Comet", "pin": "9999"}).status_code == 401
    assert client.post("/api/auth/login", json={"name": "Comet", "pin": "1234"}).status_code == 429


def test_wishlist_sharing_and_claims(client):
    admin = setup_admin(client)
    family = make_group(client, admin, "Family")
    friends = make_group(client, admin, "Friends")

    alice = register(client, family["invite_code"], "Alice")
    bob = register(client, family["invite_code"], "Bob")
    carol = register(client, family["invite_code"], "Carol")
    dave = register(client, friends["invite_code"], "Dave")  # shares no group with Alice

    a, b, c, d = (x["token"] for x in (alice, bob, carol, dave))
    alice_id = alice["user"]["id"]

    r = client.post("/api/items", json={"title": "Sled", "url": "example.com/sled", "priority": 3}, headers=auth(a))
    assert r.status_code == 201
    item = r.json()
    assert item["url"] == "https://example.com/sled"
    assert "claim" not in item  # owner never sees claim info

    bad = client.post("/api/items", json={"title": "x", "url": "javascript:alert(1)"}, headers=auth(a))
    assert bad.status_code == 422

    # Group members can see Alice's list; outsiders cannot.
    r = client.get(f"/api/users/{alice_id}/items", headers=auth(b))
    assert r.status_code == 200
    assert r.json()["items"][0]["claim"] is None
    assert client.get(f"/api/users/{alice_id}/items", headers=auth(d)).status_code == 403
    assert client.post(f"/api/items/{item['id']}/claim", headers=auth(d)).status_code == 403

    # Can't claim your own
    assert client.post(f"/api/items/{item['id']}/claim", headers=auth(a)).status_code == 400

    # Bob claims; Carol sees it's taken and can't claim
    r = client.post(f"/api/items/{item['id']}/claim", headers=auth(b))
    assert r.status_code == 200 and r.json()["claim"]["is_me"] is True
    seen = client.get(f"/api/users/{alice_id}/items", headers=auth(c)).json()["items"][0]
    assert seen["claim"]["by_name"] == "Bob" and seen["claim"]["is_me"] is False
    assert client.post(f"/api/items/{item['id']}/claim", headers=auth(c)).status_code == 409
    assert client.delete(f"/api/items/{item['id']}/claim", headers=auth(c)).status_code == 403

    # Alice still can't see the claim on her own list
    mine = client.get("/api/items/mine", headers=auth(a)).json()["items"][0]
    assert "claim" not in mine

    # Bob's shopping list
    shop = client.get("/api/claims/mine", headers=auth(b)).json()
    assert shop["recipients"][0]["owner"]["name"] == "Alice"
    assert shop["recipients"][0]["items"][0]["title"] == "Sled"

    # Bob unclaims, Carol can then claim
    assert client.delete(f"/api/items/{item['id']}/claim", headers=auth(b)).json()["claim"] is None
    assert client.post(f"/api/items/{item['id']}/claim", headers=auth(c)).status_code == 200

    # Only the owner can edit/delete
    assert client.patch(f"/api/items/{item['id']}", json={"title": "Hack"}, headers=auth(b)).status_code == 403
    r = client.patch(f"/api/items/{item['id']}", json={"title": "Red sled"}, headers=auth(a))
    assert r.json()["title"] == "Red sled"

    # Group detail
    r = client.get(f"/api/groups/{family['id']}", headers=auth(b)).json()
    names = {m["name"]: m["item_count"] for m in r["members"]}
    assert names == {"Alice": 1, "Bob": 0, "Carol": 0}
    assert client.get(f"/api/groups/{family['id']}", headers=auth(d)).status_code == 403

    assert client.delete(f"/api/items/{item['id']}", headers=auth(a)).status_code == 200
    assert client.get("/api/claims/mine", headers=auth(c)).json()["recipients"] == []


def test_admin_management(client):
    admin = setup_admin(client)
    group = make_group(client, admin)
    old_code = group["invite_code"]
    user = register(client, old_code, "Vixen", "1234")
    uid = user["user"]["id"]

    r = client.post(f"/api/admin/groups/{group['id']}/invite", headers=auth(admin))
    assert r.json()["invite_code"] != old_code
    assert client.get(f"/api/join/{old_code}").status_code == 404

    r = client.patch(f"/api/admin/users/{uid}", json={"pin": "5678"}, headers=auth(admin))
    assert r.status_code == 200
    # Old session revoked
    assert client.get("/api/me", headers=auth(user["token"])).status_code == 401
    assert client.post("/api/auth/login", json={"name": "Vixen", "pin": "5678"}).status_code == 200

    r = client.delete(f"/api/admin/groups/{group['id']}/members/{uid}", headers=auth(admin))
    assert r.json()["members"] == []
    r = client.post(f"/api/admin/groups/{group['id']}/members", json={"user_id": uid}, headers=auth(admin))
    assert [m["name"] for m in r.json()["members"]] == ["Vixen"]

    users = client.get("/api/admin/users", headers=auth(admin)).json()["users"]
    assert {u["name"] for u in users} == {"Santa", "Vixen"}

    assert client.delete(f"/api/admin/users/{users[0]['id'] if users[0]['is_admin'] else users[1]['id']}", headers=auth(admin)).status_code == 400
    assert client.delete(f"/api/admin/users/{uid}", headers=auth(admin)).status_code == 200
    assert client.delete(f"/api/admin/groups/{group['id']}", headers=auth(admin)).status_code == 200
    assert client.get("/api/admin/groups", headers=auth(admin)).json()["groups"] == []
