from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

import requests

SEARCH_URL = "https://api.mercadolibre.com/sites/MLB/search"
USER_AGENT = "NEXUS-SCOUT/0.3 (+https://github.com/netinhobh10/NEXUS-SCOUT)"


def collect_marketplace_listings(
    queries: list[str],
    access_token: str | None = None,
    timeout: int = 20,
    max_queries: int = 5,
    limit_per_query: int = 10,
) -> dict[str, Any]:
    """Collect public marketplace listing evidence using an authorized API token.

    Listing prices are competitor/reference prices, never supplier costs or proof
    of units sold. Quantity fields are not interpreted as sales volume.
    """
    checked_at = datetime.now(timezone.utc).isoformat()
    token = access_token or os.getenv("MERCADOLIVRE_ACCESS_TOKEN")
    if not token:
        return {
            "source": "Mercado Livre API (MLB)",
            "status": "needs_configuration",
            "checked_at": checked_at,
            "queries_checked": 0,
            "items_found": 0,
            "items": [],
            "note": "Configure MERCADOLIVRE_ACCESS_TOKEN via GitHub Secrets para consultar a API autorizada.",
        }

    cleaned_queries = []
    for query in queries:
        value = str(query).strip()
        if value and value not in cleaned_queries:
            cleaned_queries.append(value)
    results: list[dict[str, Any]] = []
    errors: list[str] = []

    for query in cleaned_queries[:max_queries]:
        try:
            response = requests.get(
                SEARCH_URL,
                params={"q": query, "limit": min(max(limit_per_query, 1), 50)},
                headers={
                    "Authorization": f"Bearer {token}",
                    "User-Agent": USER_AGENT,
                    "Accept": "application/json",
                },
                timeout=timeout,
            )
            response.raise_for_status()
            payload = response.json()
            for item in payload.get("results", []):
                results.append({
                    "query": query,
                    "title": str(item.get("title") or "").strip(),
                    "price_brl": item.get("price"),
                    "currency": item.get("currency_id"),
                    "url": item.get("permalink"),
                    "listing_id": item.get("id"),
                    "seller_id": item.get("seller", {}).get("id"),
                    "condition": item.get("condition"),
                    "available_quantity_reference": item.get("available_quantity"),
                    "shipping_free": item.get("shipping", {}).get("free_shipping"),
                    "source": "Mercado Livre API (MLB)",
                    "evidence_type": "competitor_listing_price",
                    "sales_volume_confirmed": False,
                    "supplier_price_confirmed": False,
                    "checked_at": checked_at,
                })
        except (requests.RequestException, ValueError, TypeError) as exc:
            errors.append(f"{query}: {type(exc).__name__}: {exc}")

    if errors and not results:
        status = "error"
    elif errors:
        status = "partial"
    else:
        status = "ok" if results else "empty"

    return {
        "source": "Mercado Livre API (MLB)",
        "status": status,
        "checked_at": checked_at,
        "queries_checked": min(len(cleaned_queries), max_queries),
        "items_found": len(results),
        "items": results,
        "errors": errors,
        "note": "Preços de anúncios concorrentes; não são preços de fornecedor nem comprovam vendas realizadas.",
    }
