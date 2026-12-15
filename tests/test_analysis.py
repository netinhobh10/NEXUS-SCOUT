import pytest

from nexus_scout.analysis import calculate_profit, evaluate_lead


def test_profit_calculation():
    result = calculate_profit(40, 100, fees=15, shipping=10)
    assert result == {"net_profit_brl": 35.0, "net_margin_percent": 35.0}


def test_zero_selling_price_has_zero_margin():
    assert calculate_profit(10, 0)["net_margin_percent"] == 0.0


def test_negative_cost_is_rejected():
    with pytest.raises(ValueError):
        calculate_profit(-1, 10)


def test_trend_is_not_marked_as_validated_opportunity():
    lead = evaluate_lead({"title": "Exemplo", "evidence_type": "trend_signal"})
    assert lead["status"] == "lead_to_research"
    assert lead["net_profit_brl"] is None
