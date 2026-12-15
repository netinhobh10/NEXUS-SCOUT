from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import feedparser
import requests

TRENDS_RSS = "https://trends.google.com/trending/rss?geo=BR"
USER_AGENT = "NEXUS-SCOUT/0.1 (+https://github.com/netinhobh10/NEXUS-SCOUT)"


def collect_trends(timeout: int = 20) -> dict[str, Any]:
    """Coleta sinais de tendência do feed público do Google Trends Brasil.

    O feed indica interesse relativo/assuntos em alta; não representa vendas,
    unidades comercializadas, preço de compra ou disponibilidade de estoque.
    """
    checked_at = datetime.now(timezone.utc).isoformat()
    try:
        response = requests.get(
            TRENDS_RSS,
            headers={"User-Agent": USER_AGENT},
            timeout=timeout,
        )
        response.raise_for_status()
        parsed = feedparser.parse(response.content)
        items = []
        for entry in parsed.entries:
            items.append({
                "title": str(entry.get("title", "")).strip(),
                "url": entry.get("link"),
                "published": entry.get("published"),
                "source": "Google Trends Brasil (RSS)",
                "evidence_type": "trend_signal",
                "sales_volume_confirmed": False,
                "supplier_price_confirmed": False,
            })
        return {
            "source": "Google Trends Brasil (RSS)",
            "status": "ok" if items else "empty",
            "checked_at": checked_at,
            "items_found": len(items),
            "items": items,
            "note": "Sinal de interesse; não comprova vendas nem oportunidade de revenda.",
        }
    except requests.RequestException as exc:
        return {
            "source": "Google Trends Brasil (RSS)",
            "status": "error",
            "checked_at": checked_at,
            "items_found": 0,
            "items": [],
            "error": f"{type(exc).__name__}: {exc}",
        }
