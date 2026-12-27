"""The feature end to end: real routes and a real database."""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

URL = "/api/items"


def test_item_lifecycle(client: TestClient) -> None:
    created = client.post(URL, json={"name": "Lamp", "description": "Bright"})
    assert created.status_code == 201
    item = created.json()
    assert item == {"id": item["id"], "name": "Lamp", "description": "Bright"}

    item_url = f"{URL}/{item['id']}"
    assert client.get(item_url).json() == item

    replaced = client.put(item_url, json={"name": "Desk lamp"})
    assert replaced.status_code == 200
    assert replaced.json() == {**item, "name": "Desk lamp", "description": ""}
    assert client.get(item_url).json() == replaced.json()

    assert client.delete(item_url).status_code == 204
    assert client.get(item_url).status_code == 404


def test_list_is_sorted_and_paged(client: TestClient) -> None:
    for name in ["Chair", "Apron", "Desk", "Bowl"]:
        client.post(URL, json={"name": name})

    def names(query: str = "") -> list[str]:
        return [item["name"] for item in client.get(URL + query).json()]

    assert names() == ["Apron", "Bowl", "Chair", "Desk"]
    assert names("?limit=2&offset=1") == ["Bowl", "Chair"]


@pytest.mark.parametrize(
    "query", ["limit=0", "limit=101", "offset=-1", f"offset={10**20}"]
)
def test_out_of_range_paging_is_rejected(client: TestClient, query: str) -> None:
    assert client.get(f"{URL}?{query}").status_code == 422


def test_duplicate_name_is_a_conflict(client: TestClient) -> None:
    client.post(URL, json={"name": "Lamp"})

    response = client.post(URL, json={"name": " Lamp "})

    assert response.status_code == 409
    assert response.json() == {"detail": "An item named 'Lamp' already exists"}


@pytest.mark.parametrize("name", ["", "   ", "x" * 101, None])
def test_invalid_names_are_rejected(client: TestClient, name: str | None) -> None:
    assert client.post(URL, json={"name": name}).status_code == 422


def test_missing_item_is_not_found(client: TestClient) -> None:
    item_id = uuid4()

    response = client.get(f"{URL}/{item_id}")

    assert response.status_code == 404
    assert response.json() == {"detail": f"No item with id {item_id}"}
