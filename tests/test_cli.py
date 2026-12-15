import json
from pathlib import Path

from nexus_scout.cli import DATA, main


def test_cli_creates_empty_honest_report():
    main()
    report = json.loads((DATA / "opportunities.json").read_text(encoding="utf-8"))
    assert report["capital_limit_brl"] == 1000.0
    assert report["items"] == []
    assert "não há oportunidades validadas" in report["message"].lower()
