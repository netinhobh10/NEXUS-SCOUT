from nexus_scout.sources.competitor_summary import summarize_competitor_prices


def test_summarizes_brl_listing_prices_without_claiming_sales():
    result = summarize_competitor_prices([
        {"query": "garrafa térmica", "price_brl": 50, "currency": "BRL"},
        {"query": "garrafa térmica", "price_brl": 70, "currency": "BRL"},
        {"query": "garrafa térmica", "price_brl": 90, "currency": "BRL"},
    ])[0]
    assert result["listing_count"] == 3
    assert result["valid_brl_price_count"] == 3
    assert result["minimum_listing_price_brl"] == 50
    assert result["median_listing_price_brl"] == 70
    assert result["maximum_listing_price_brl"] == 90
    assert result["supplier_price_confirmed"] is False
    assert result["sales_volume_confirmed"] is False


def test_ignores_invalid_prices_and_non_brl_currency():
    result = summarize_competitor_prices([
        {"query": "produto", "price_brl": None, "currency": "BRL"},
        {"query": "produto", "price_brl": 25, "currency": "USD"},
        {"query": "produto", "price_brl": -1, "currency": "BRL"},
        {"query": "produto", "price_brl": 40, "currency": "BRL"},
    ])[0]
    assert result["listing_count"] == 4
    assert result["valid_brl_price_count"] == 1
    assert result["median_listing_price_brl"] == 40


def test_skips_items_without_query():
    assert summarize_competitor_prices([{"price_brl": 12}]) == []
