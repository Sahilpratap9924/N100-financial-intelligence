import pytest


@pytest.mark.usefixtures("client")
def test_portfolio(client):

    response = client.get("/api/v1/portfolio/stats")

    assert response.status_code in [200, 404]
