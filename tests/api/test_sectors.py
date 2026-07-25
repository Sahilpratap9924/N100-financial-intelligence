import pytest


@pytest.mark.usefixtures("client")
def test_sectors(client):

    response = client.get("/api/v1/sectors")

    assert response.status_code == 200

    assert isinstance(response.json(), list)
