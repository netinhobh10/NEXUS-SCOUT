import pytest

from nexus_scout.opportunity_engine_v2 import (
    CAPITAL_LIMIT_BRL,
    OpportunityEvidence,
    evaluate_opportunity,
)


def complete_evidence(**overrides):
    values = dict(
        product_name="Produto de teste",
        supplier_name="Fornecedor Exemplo",
        supplier_url="https://fornecedor.example/produto",
        supplier_price_brl=30.0,
        selling_price_brl=80.0,
        inbound_freight_brl=3.0,
        marketplace_fees_brl=8.0,
        packaging_brl=2.0,
        outbound_shipping_brl=5.0,
        other_costs_brl=2.0,
        competitor_count=5,
        competitor_median_price_brl=82.0,
        demand_evidence_confirmed=True,
        sales_volume_confirmed=True,
        supplier_price_confirmed=True,
        evidence_sources=("fonte-teste",),
    )
    values.update(overrides)
    return OpportunityEvidence(**values)


def test_verified_profitable_opportunity_can_be_buy():
    result = evaluate_opportunity(complete_evidence())
    assert result["status"] == "BUY"
    assert result["total_cost_brl"] == 50.0
    assert result["net_profit_brl"] == 30.0
    assert result["net_margin"] == 0.375


def test_trend_or_unverified_data_never_becomes_buy():
    result = evaluate_opportunity(
        OpportunityEvidence(product_name="Produto em tendência")
    )
    assert result["status"] == "INVESTIGATE"
    assert result["net_profit_brl"] is None
    assert result["blockers"]


def test_missing_supplier_url_blocks_buy():
    result = evaluate_opportunity(complete_evidence(supplier_url=None))
    assert result["status"] == "INVESTIGATE"
    assert result["supplier_verified"] is False


def test_unconfirmed_sales_volume_blocks_buy():
    result = evaluate_opportunity(complete_evidence(sales_volume_confirmed=False))
    assert result["status"] == "INVESTIGATE"


def test_capital_limit_blocks_buy():
    result = evaluate_opportunity(
        complete_evidence(supplier_price_brl=990.0, selling_price_brl=1_200.0),
        capital_limit_brl=CAPITAL_LIMIT_BRL,
    )
    assert result["status"] == "INVESTIGATE"
    assert any("excede" in reason for reason in result["blockers"])


def test_low_margin_blocks_buy():
    result = evaluate_opportunity(complete_evidence(selling_price_brl=55.0))
    assert result["status"] == "INVESTIGATE"
    assert any("Margem" in reason for reason in result["blockers"])


def test_negative_cost_is_rejected_as_missing_invalid():
    result = evaluate_opportunity(complete_evidence(packaging_brl=-1.0))
    assert result["status"] == "INVESTIGATE"
    assert any("packaging_brl" in reason for reason in result["blockers"])


def test_invalid_configuration_raises():
    with pytest.raises(ValueError):
        evaluate_opportunity(complete_evidence(), capital_limit_brl=0)
