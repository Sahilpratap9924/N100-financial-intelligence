import pytest


@pytest.mark.usefixtures("client")
def test_documents(client):

    response = client.get("/api/v1/documents")

    assert response.status_code == 200


@pytest.mark.usefixtures("client")
def test_company_documents(client):

    response = client.get("/api/v1/documents/TCS")

    assert response.status_code in [200, 404]
