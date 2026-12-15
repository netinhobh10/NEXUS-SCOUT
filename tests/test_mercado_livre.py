from nexus_scout.sources.mercado_livre import collect_marketplace_listings


def test_marketplace_requires_token(monkeypatch):
    monkeypatch.delenv("MERCADOLIVRE_ACCESS_TOKEN", raising=False)
    result = collect_marketplace_listings(["fone bluetooth"], access_token="")
    assert result["status"] == "needs_configuration"
    assert result["items"] == []


def test_marketplace_normalizes_listing(monkeypatch):
    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "results": [{
                    "id": "MLB123",
                    "title": "Produto exemplo",
                    "price": 89.9,
                    "currency_id": "BRL",
                    "permalink": "https://produto.mercadolivre.com.br/MLB-123",
                    "seller": {"id": 1234},
                    "condition": "new",
                    "available_quantity": 50,
                    "shipping": {"free_shipping": True},
                }]
            }

    def fake_get(*args, **kwargs):
        return Response()

    monkeypatch.setattr("nexus_scout.sources.mercado_livre.requests.get", fake_get)
    result = collect_marketplace_listings(["produto exemplo"], access_token="test-token")
    assert result["status"] == "ok"
    assert result["items"][0]["price_brl"] == 89.9
    assert result["items"][0]["sales_volume_confirmed"] is False
    assert result["items"][0]["supplier_price_confirmed"] is False
