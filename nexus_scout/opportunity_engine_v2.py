"""Conservative decision engine for NEXUS SCOUT 2.0.

This module deliberately separates market signals from verified commercial facts.
A trend or marketplace listing alone must never become a buy recommendation.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Optional
from urllib.parse import urlparse


CAPITAL_LIMIT_BRL = 1_000.0
MIN_NET_MARGIN = 0.20


@dataclass(frozen=True)
class OpportunityEvidence:
    product_name: str
    supplier_name: Optional[str] = None
    supplier_url: Optional[str] = None
    supplier_price_brl: Optional[float] = None
    selling_price_brl: Optional[float] = None
    inbound_freight_brl: Optional[float] = None
    marketplace_fees_brl: Optional[float] = None
    packaging_brl: Optional[float] = None
    outbound_shipping_brl: Optional[float] = None
    other_costs_brl: Optional[float] = None
    competitor_count: int = 0
    competitor_median_price_brl: Optional[float] = None
    demand_evidence_confirmed: bool = False
    sales_volume_confirmed: bool = False
    supplier_price_confirmed: bool = False
    evidence_sources: tuple[str, ...] = ()


def _valid_http_url(value: Optional[str]) -> bool:
    if not value:
        return False
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _nonnegative(value: Optional[float]) -> bool:
    return value is not None and value >= 0


def evaluate_opportunity(
    evidence: OpportunityEvidence,
    capital_limit_brl: float = CAPITAL_LIMIT_BRL,
    minimum_net_margin: float = MIN_NET_MARGIN,
) -> dict:
    """Evaluate an opportunity without inventing missing supplier or demand data.

    BUY is allowed only when supplier price, sales volume, demand, sale price,
    and every cost component are explicitly confirmed/provided.
    """
    if not evidence.product_name.strip():
        raise ValueError("product_name não pode ficar vazio")
    if capital_limit_brl <= 0:
        raise ValueError("capital_limit_brl deve ser maior que zero")
    if not 0 <= minimum_net_margin < 1:
        raise ValueError("minimum_net_margin deve estar entre 0 e 1")

    costs = {
        "supplier_price_brl": evidence.supplier_price_brl,
        "inbound_freight_brl": evidence.inbound_freight_brl,
        "marketplace_fees_brl": evidence.marketplace_fees_brl,
        "packaging_brl": evidence.packaging_brl,
        "outbound_shipping_brl": evidence.outbound_shipping_brl,
        "other_costs_brl": evidence.other_costs_brl,
    }
    missing_costs = [key for key, value in costs.items() if not _nonnegative(value)]
    supplier_link_valid = _valid_http_url(evidence.supplier_url)
    supplier_verified = (
        evidence.supplier_price_confirmed
        and evidence.supplier_name is not None
        and bool(evidence.supplier_name.strip())
        and supplier_link_valid
        and _nonnegative(evidence.supplier_price_brl)
    )
    sale_price_valid = _nonnegative(evidence.selling_price_brl) and evidence.selling_price_brl > 0

    total_cost = None
    net_profit = None
    net_margin = None
    investment = None
    if not missing_costs and sale_price_valid:
        total_cost = round(sum(float(v) for v in costs.values()), 2)
        net_profit = round(float(evidence.selling_price_brl) - total_cost, 2)
        net_margin = round(net_profit / float(evidence.selling_price_brl), 4)
        investment = round(total_cost, 2)

    blockers = []
    if not supplier_verified:
        blockers.append("Fornecedor, link e preço de compra ainda não foram confirmados.")
    if not evidence.demand_evidence_confirmed:
        blockers.append("Não há evidência de demanda confirmada.")
    if not evidence.sales_volume_confirmed:
        blockers.append("Volume de vendas não foi confirmado por fonte confiável.")
    if not sale_price_valid:
        blockers.append("Preço de venda válido não informado.")
    if missing_costs:
        blockers.append("Custos ausentes ou inválidos: " + ", ".join(missing_costs))
    if evidence.competitor_count < 1 or not _nonnegative(evidence.competitor_median_price_brl):
        blockers.append("Concorrência/preço mediano ainda não foram verificados.")
    if investment is not None and investment > capital_limit_brl:
        blockers.append(f"Investimento estimado excede o limite de R$ {capital_limit_brl:.2f}.")
    if net_profit is not None and net_profit <= 0:
        blockers.append("Lucro líquido estimado não é positivo.")
    if net_margin is not None and net_margin < minimum_net_margin:
        blockers.append(f"Margem líquida abaixo do mínimo de {minimum_net_margin:.0%}.")

    eligible = not blockers
    status = "BUY" if eligible else "INVESTIGATE"
    if eligible:
        confidence = "high"
    elif supplier_verified and evidence.demand_evidence_confirmed:
        confidence = "medium"
    else:
        confidence = "low"

    return {
        "product_name": evidence.product_name,
        "status": status,
        "confidence": confidence,
        "capital_limit_brl": round(capital_limit_brl, 2),
        "supplier_verified": supplier_verified,
        "demand_evidence_confirmed": evidence.demand_evidence_confirmed,
        "sales_volume_confirmed": evidence.sales_volume_confirmed,
        "supplier_url": evidence.supplier_url if supplier_link_valid else None,
        "total_cost_brl": total_cost,
        "investment_brl": investment,
        "selling_price_brl": evidence.selling_price_brl if sale_price_valid else None,
        "net_profit_brl": net_profit,
        "net_margin": net_margin,
        "competitor_count": evidence.competitor_count,
        "competitor_median_price_brl": evidence.competitor_median_price_brl,
        "evidence_sources": list(evidence.evidence_sources),
        "blockers": blockers,
        "input": asdict(evidence),
    }
