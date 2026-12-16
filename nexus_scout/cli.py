from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from nexus_scout.analysis import evaluate_lead
from nexus_scout.sources.google_trends import collect_trends
from nexus_scout.sources.mercado_livre import collect_marketplace_listings
from nexus_scout.sources.competitor_summary import summarize_competitor_prices

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CAPITAL_LIMIT = 1000.0


def main() -> None:
    DATA.mkdir(exist_ok=True)
    now = datetime.now(timezone.utc).isoformat()
    source_result = collect_trends()
    trend_items = source_result.get("items", [])
    leads = [
        evaluate_lead({**item, "checked_at": source_result["checked_at"]}, CAPITAL_LIMIT)
        for item in trend_items
        if item.get("title")
    ]

    marketplace_result = collect_marketplace_listings(
        [item.get("title", "") for item in trend_items if item.get("title")]
    )
    status = {
        "project": "NEXUS SCOUT", "version": "0.3.0", "generated_at": now,
        "status": "completed" if source_result["status"] in {"ok", "empty"} else "partial",
        "capital_limit_brl": CAPITAL_LIMIT,
        "sources": [
            {key: value for key, value in source_result.items() if key != "items"},
            {key: value for key, value in marketplace_result.items() if key != "items"},
        ],
        "notes": [
            "Google Trends fornece sinais de interesse, não volume de vendas.",
            "Anúncios do Mercado Livre são referências de concorrência, não preços de fornecedor.",
            "Quantidade disponível no anúncio não é interpretada como unidades vendidas.",
            "Nenhuma margem é presumida; custo de fornecedor, frete e taxas ainda precisam ser comprovados.",
        ],
    }
    opportunities = {
        "generated_at": now,
        "capital_limit_brl": CAPITAL_LIMIT,
        "items": [],
        "validated_opportunities": [],
        "leads_to_research": leads,
        "marketplace_listings": marketplace_result.get("items", []),
        "competitor_price_summaries": summarize_competitor_prices(marketplace_result.get("items", [])),
        "message": "Não há oportunidades validadas. Leads e preços de anúncios ainda precisam de fornecedor, custo total, taxas e preço de venda verificáveis.",
    }
    (DATA / "run_status.json").write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "opportunities.json").write_text(json.dumps(opportunities, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"NEXUS SCOUT 0.3.0 — Trends: {source_result['status']} ({source_result['items_found']} sinais)")
    print(f"Mercado Livre: {marketplace_result['status']} ({marketplace_result['items_found']} anúncios)")
    print(f"Leads para pesquisa: {len(leads)} | Oportunidades validadas: 0")


if __name__ == "__main__":
    main()
