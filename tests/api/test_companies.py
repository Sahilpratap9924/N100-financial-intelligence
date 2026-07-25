import pytest


@pytest.mark.usefixtures("client")
def test_companies(client):

    response = client.get("/api/v1/companies")

    assert response.status_code == 200

    assert isinstance(response.json(), list)
