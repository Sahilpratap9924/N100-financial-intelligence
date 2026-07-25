import pytest


@pytest.mark.usefixtures("client")
def test_peers(client):

    response = client.get("/api/v1/peers/TCS")

    assert response.status_code in [200, 404]
