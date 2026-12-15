from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def main() -> None:
    DATA.mkdir(exist_ok=True)
    now = datetime.now(timezone.utc).isoformat()
    status = {
        "project": "NEXUS SCOUT",
        "version": "0.1.0",
        "generated_at": now,
        "status": "initialized",
        "capital_limit_brl": 1000.0,
        "sources": [],
        "notes": [
            "Nenhuma fonte comercial foi habilitada nesta versão inicial.",
            "Nenhum produto ou volume de vendas foi presumido."
        ],
    }
    opportunities = {
        "generated_at": now,
        "capital_limit_brl": 1000.0,
        "items": [],
        "message": "Ainda não há oportunidades validadas. Configure e valide fontes de dados."
    }
    (DATA / "run_status.json").write_text(
        json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (DATA / "opportunities.json").write_text(
        json.dumps(opportunities, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("NEXUS SCOUT inicializado.")
    print("Nenhuma oportunidade foi inventada ou marcada como validada.")
    print(f"Arquivos gerados em: {DATA}")


if __name__ == "__main__":
    main()
