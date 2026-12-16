import requests
import pytest

from nexus_scout.sources.pricebuddy import (
    PriceBuddyAPIError,
    PriceBuddyClient,
)


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self.payload = payload
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            error = requests.HTTPError("failure")
            error.response = self
            raise error

    def json(self):
        return self.payload


class FakeSession:
    def __init__(self, response):
        self.response = response
        self.headers = {}
        self.calls = []

    def get(self, url, params=None, timeout=None):
        self.calls.append((url, params, timeout))
        return self.response


def test_list_products_uses_bearer_token_and_returns_data():
    session = FakeSession(FakeResponse({"data": [{"id": 1, "title": "Fone"}]}))
    client = PriceBuddyClient("http://localhost:8080", "secret-token", session=session)

    result = client.list_products()

    assert result == [{"id": 1, "title": "Fone"}]
    assert session.headers["Authorization"] == "Bearer secret-token"
    assert session.calls[0][0] == "http://localhost:8080/api/products"


def test_product_observations_never_claim_supplier_or_sales_volume():
    product = {
        "title": "Fone",
        "price_cache": [
            {"price": 199.9, "currency": "BRL", "store_name": "Loja A"},
            {"price": 25, "currency": "USD", "store_name": "Loja B"},
            {"price": None, "currency": "BRL"},
        ],
    }

    observations = PriceBuddyClient.extract_price_observations(product)

    assert len(observations) == 2
    assert observations[0]["price_brl"] == 199.9
    assert observations[1]["price_brl"] is None
    assert all(item["supplier_price_confirmed"] is False for item in observations)
    assert all(item["sales_volume_confirmed"] is False for item in observations)


def test_invalid_pagination_is_rejected():
    client = PriceBuddyClient("http://localhost:8080/api", "token")
    with pytest.raises(ValueError):
        client.list_products(per_page=101)


def test_forbidden_response_has_safe_message():
    session = FakeSession(FakeResponse({"message": "Forbidden"}, status_code=403))
    client = PriceBuddyClient("http://localhost:8080/api", "token", session=session)

    with pytest.raises(PriceBuddyAPIError, match="permissões"):
        client.list_products()
