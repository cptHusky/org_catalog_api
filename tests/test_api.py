import os
from fastapi.testclient import TestClient
from app.main import app

API_KEY = os.getenv("API_KEY", "supersecretkey")
headers = {"X-API-Key": API_KEY}

client = TestClient(app)

def test_docs_secured():
    r = client.get("/docs")
    assert r.status_code == 200

def test_list_buildings():
    r = client.get("/buildings", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert len(data) >= 4

def test_org_by_id():
    r = client.get("/organizations/1", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert data["name"] == 'ООО "Рога и Копыта"'
    assert len(data["phones"]) >= 1
    assert len(data["activities"]) >= 1
    assert data["building"]["address"]

def test_orgs_in_building():
    r = client.get("/buildings/1/organizations", headers=headers)
    assert r.status_code == 200
    names = [x["name"] for x in r.json()]
    assert 'ООО "Рога и Копыта"' in names

def test_orgs_by_activity_id():
    r = client.get("/organizations/by-activity/6", headers=headers)
    assert r.status_code == 200
    names = [x["name"] for x in r.json()]
    assert 'ООО "АвтоМир"' in names

def test_search_by_name():
    r = client.get("/organizations", params={"q": "Авто"}, headers=headers)
    assert r.status_code == 200
    names = [x["name"] for x in r.json()]
    assert any("Авто" in n for n in names)

def test_near_radius():
    params = {"lat": 55.7559, "lon": 37.6175, "radius_m": 1000}
    r = client.get("/organizations/near", params=params, headers=headers)
    assert r.status_code == 200
    names = [x["name"] for x in r.json()]
    assert 'ООО "Рога и Копыта"' in names

def test_in_bbox():
    params = {"min_lat": 55.74, "min_lon": 37.58, "max_lat": 55.79, "max_lon": 37.66}
    r = client.get("/organizations/in-bbox", params=params, headers=headers)
    assert r.status_code == 200
    names = [x["name"] for x in r.json()]
    assert 'ООО "Рога и Копыта"' in names
