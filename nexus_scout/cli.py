from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from nexus_scout.analysis import evaluate_lead
from nexus_scout.sources.google_trends import collect_trends

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CAPITAL_LIMIT = 1000.0


def main() -> None:
    DATA.mkdir(exist_ok=True)
    now = datetime.now(timezone.utc).isoformat()
    source_result = collect_trends()
    leads = [
        evaluate_lead({**item, "checked_at": source_result["checked_at"]}, CAPITAL_LIMIT)
        for item in source_result.get("items", [])
        if item.get("title")
    ]
    status = {
        "project": "NEXUS SCOUT", "version": "0.2.1", "generated_at": now,
        "status": "completed" if source_result["status"] in {"ok", "empty"} else "partial",
        "capital_limit_brl": CAPITAL_LIMIT,
        "sources": [{key: value for key, value in source_result.items() if key != "items"}],
        "notes": [
            "Google Trends fornece sinais de interesse, não volume de vendas.",
            "Nenhum preço de fornecedor ou margem é presumido.",
            "Leads precisam de validação comercial antes de qualquer investimento.",
        ],
    }
    opportunities = {
        "generated_at": now,
        "capital_limit_brl": CAPITAL_LIMIT,
        "items": [],
        "validated_opportunities": [],
        "leads_to_research": leads,
        "message": "Não há oportunidades validadas. Os sinais encontrados são apenas leads para pesquisa; faltam fornecedor, custo total e preço de venda verificáveis.",
    }
    (DATA / "run_status.json").write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "opportunities.json").write_text(json.dumps(opportunities, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"NEXUS SCOUT 0.2.1 — fonte: {source_result['status']} ({source_result['items_found']} sinais)")
    print(f"Leads para pesquisa: {len(leads)} | Oportunidades validadas: 0")


if __name__ == "__main__":
    main()
