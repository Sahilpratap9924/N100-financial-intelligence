import pytest


@pytest.mark.usefixtures("client")
def test_screener(client):

    response = client.get("/api/v1/screener")

    assert response.status_code == 200

    assert isinstance(response.json(), list)


@pytest.mark.usefixtures("client")
def test_screener_filter(client):

    response = client.get("/api/v1/screener?min_roe=20")

    assert response.status_code == 200
