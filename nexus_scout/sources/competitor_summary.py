"""Evidence-safe summaries of marketplace competitor listings.

Marketplace asking prices are not supplier costs and do not prove completed sales.
"""
from __future__ import annotations

from statistics import median
from typing import Any


def summarize_competitor_prices(listings: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Group listing asking prices by search query without inferring sales volume."""
    grouped: dict[str, list[dict[str, Any]]] = {}
    for item in listings:
        query = str(item.get("query") or "").strip()
        if not query:
            continue
        grouped.setdefault(query, []).append(item)

    summaries = []
    for query, items in sorted(grouped.items()):
        prices = []
        for item in items:
            value = item.get("price_brl")
            currency = str(item.get("currency") or "BRL").upper()
            if currency != "BRL" or isinstance(value, bool):
                continue
            try:
                price = float(value)
            except (TypeError, ValueError):
                continue
            if price > 0 and price < float("inf"):
                prices.append(price)

        summaries.append({
            "query": query,
            "listing_count": len(items),
            "valid_brl_price_count": len(prices),
            "minimum_listing_price_brl": round(min(prices), 2) if prices else None,
            "median_listing_price_brl": round(median(prices), 2) if prices else None,
            "maximum_listing_price_brl": round(max(prices), 2) if prices else None,
            "supplier_price_confirmed": False,
            "sales_volume_confirmed": False,
            "evidence_type": "marketplace_competitor_asking_prices",
            "warning": (
                "Faixa de preços anunciados para pesquisa de concorrência; "
                "não comprova vendas realizadas nem preço de fornecedor."
            ),
        })
    return summaries
