from __future__ import annotations

from typing import Any


def evaluate_lead(item: dict[str, Any], capital_limit: float = 1000.0) -> dict[str, Any]:
    """Classifica a evidência sem converter tendência em venda confirmada."""
    title = str(item.get("title", "")).strip()
    return {
        "name": title,
        "status": "lead_to_research",
        "recommendation": "Pesquisar produto específico, fornecedor e preço antes de investir.",
        "capital_limit_brl": capital_limit,
        "supplier": None,
        "purchase_price_brl": None,
        "selling_price_brl": None,
        "fees_brl": None,
        "shipping_brl": None,
        "net_profit_brl": None,
        "net_margin_percent": None,
        "sales_volume": None,
        "evidence": [{
            "source": item.get("source"),
            "url": item.get("url"),
            "checked_at": item.get("checked_at"),
            "type": item.get("evidence_type", "unknown"),
        }],
        "decision": "Dados insuficientes para recomendar compra.",
    }


def calculate_profit(
    purchase_price: float,
    selling_price: float,
    fees: float = 0.0,
    shipping: float = 0.0,
    other_costs: float = 0.0,
) -> dict[str, float]:
    values = [purchase_price, selling_price, fees, shipping, other_costs]
    if any(value < 0 for value in values):
        raise ValueError("Custos e preços não podem ser negativos.")
    profit = selling_price - sum([purchase_price, fees, shipping, other_costs])
    margin = (profit / selling_price * 100) if selling_price else 0.0
    return {"net_profit_brl": round(profit, 2), "net_margin_percent": round(margin, 2)}
