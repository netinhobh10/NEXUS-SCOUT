"""Read-only client for a self-hosted PriceBuddy API instance.

PriceBuddy observations are price-monitoring evidence only. They do not prove
supplier cost, completed sales, or sales volume.
"""
from __future__ import annotations

from typing import Any, Optional
from urllib.parse import quote

import requests


class PriceBuddyAPIError(RuntimeError):
    """Sanitised error returned by the PriceBuddy adapter."""


class PriceBuddyClient:
    def __init__(
        self,
        base_url: str,
        api_token: str,
        timeout: float = 15.0,
        session: Optional[requests.Session] = None,
    ) -> None:
        if not base_url or not base_url.strip():
            raise ValueError("PRICEBUDDY_BASE_URL não informado")
        if not api_token or not api_token.strip():
            raise ValueError("PRICEBUDDY_API_TOKEN não informado")
        if timeout <= 0:
            raise ValueError("timeout deve ser maior que zero")

        self.base_url = base_url.rstrip("/")
        if not self.base_url.endswith("/api"):
            self.base_url += "/api"
        self.timeout = timeout
        self.session = session or requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {api_token.strip()}",
            "Accept": "application/json",
        })

    def _get(self, path: str, params: Optional[dict[str, Any]] = None) -> dict:
        url = f"{self.base_url}/{path.lstrip('/')}"
        try:
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            payload = response.json()
        except requests.Timeout as exc:
            raise PriceBuddyAPIError("Tempo limite ao consultar PriceBuddy.") from exc
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else "HTTP"
            if status == 401 or status == 403:
                message = "Acesso negado pelo PriceBuddy. Verifique o token e suas permissões."
            else:
                message = f"PriceBuddy respondeu com erro HTTP {status}."
            raise PriceBuddyAPIError(message) from exc
        except requests.RequestException as exc:
            raise PriceBuddyAPIError("Não foi possível conectar ao PriceBuddy.") from exc
        except ValueError as exc:
            raise PriceBuddyAPIError("PriceBuddy retornou JSON inválido.") from exc

        if not isinstance(payload, dict):
            raise PriceBuddyAPIError("Formato inesperado na resposta do PriceBuddy.")
        return payload

    def list_products(self, page: int = 1, per_page: int = 50) -> list[dict]:
        """List tracked products. Does not infer demand or completed sales."""
        if page < 1:
            raise ValueError("page deve ser maior que zero")
        if not 1 <= per_page <= 100:
            raise ValueError("per_page deve estar entre 1 e 100")
        payload = self._get("products", {"page": page, "per_page": per_page})
        data = payload.get("data", [])
        if not isinstance(data, list):
            raise PriceBuddyAPIError("Lista de produtos inválida na resposta do PriceBuddy.")
        return [item for item in data if isinstance(item, dict)]

    def get_product(self, product_id: int | str, insights: bool = True) -> dict:
        """Fetch one tracked product and optionally its cached price insights."""
        identifier = quote(str(product_id), safe="")
        params = {"include": "insights"} if insights else None
        payload = self._get(f"products/{identifier}", params)
        data = payload.get("data")
        if not isinstance(data, dict):
            raise PriceBuddyAPIError("Produto não encontrado ou resposta inválida.")
        return data

    @staticmethod
    def extract_price_observations(product: dict) -> list[dict]:
        """Normalise listing observations without inventing supplier/sales facts."""
        title = str(product.get("title") or "").strip()
        observations = []
        for listing in product.get("price_cache") or []:
            if not isinstance(listing, dict):
                continue
            price = listing.get("price")
            if isinstance(price, bool):
                continue
            try:
                numeric_price = float(price)
            except (TypeError, ValueError):
                continue
            if numeric_price <= 0 or numeric_price == float("inf") or numeric_price != numeric_price:
                continue
            observations.append({
                "product_name": title,
                "store_name": listing.get("store_name") or listing.get("store"),
                "price_brl": round(numeric_price, 2) if listing.get("currency", "BRL") == "BRL" else None,
                "currency": listing.get("currency"),
                "last_checked": listing.get("last_checked"),
                "check_failed": bool(listing.get("check_failed", False)),
                "evidence_type": "pricebuddy_observed_listing_price",
                "supplier_price_confirmed": False,
                "sales_volume_confirmed": False,
            })
        return observations
