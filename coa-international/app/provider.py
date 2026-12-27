"""Public JSON market-data adapter. No endpoint is assumed or hard-coded."""
from __future__ import annotations
import os
from typing import Any
import httpx

FIELD_MAP = {
    "item_id": os.getenv("FIELD_ITEM_ID", "item_id"),
    "name": os.getenv("FIELD_NAME", "name"),
    "category": os.getenv("FIELD_CATEGORY", "category"),
    "price": os.getenv("FIELD_PRICE", "price"),
    "quantity": os.getenv("FIELD_QUANTITY", "quantity"),
    "currency": os.getenv("FIELD_CURRENCY", "currency"),
    "market_type": os.getenv("FIELD_MARKET_TYPE", "market_type"),
    "listed_at": os.getenv("FIELD_LISTED_AT", "listed_at"),
}

class ProviderNotConfigured(RuntimeError):
    pass

def _path(obj: Any, dotted: str) -> Any:
    value = obj
    for part in dotted.split("."):
        if not part:
            continue
        if isinstance(value, dict):
            value = value.get(part)
        else:
            return None
    return value

async def fetch_listings() -> list[dict]:
    url = os.getenv("MARKET_API_URL", "").strip()
    if not url:
        raise ProviderNotConfigured(
            "未配置已验证的公开行情接口。CoA Index 是静态游戏资料，不提供实时拍卖价格。"
        )
    timeout = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "15"))
    headers = {"Accept": "application/json", "User-Agent": "CoA-International-Market-Monitor/0.1"}
    api_key = os.getenv("MARKET_API_KEY", "").strip()
    if api_key:
        # Only use a key explicitly issued for this public API; never put game login tokens here.
        headers["Authorization"] = f"Bearer {api_key}"
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=False) as client:
        response = await client.get(url, headers=headers, params={"region": os.getenv("MARKET_REGION", "asia")})
        response.raise_for_status()
        payload = response.json()

    items = _path(payload, os.getenv("ITEMS_PATH", "items")) if isinstance(payload, dict) else payload
    if not isinstance(items, list):
        raise ValueError("数据源格式不匹配：响应必须是数组或包含 items 数组的 JSON 对象。")

    normalized = []
    for raw in items:
        if not isinstance(raw, dict):
            continue
        row = {key: _path(raw, source) for key, source in FIELD_MAP.items()}
        if row["item_id"] is None or row["name"] is None or row["price"] is None:
            continue
        try:
            price = float(row["price"])
            quantity = int(row["quantity"] or 1)
        except (TypeError, ValueError):
            continue
        if price < 0 or quantity < 1:
            continue
        normalized.append({
            "item_id": str(row["item_id"]),
            "name": str(row["name"]),
            "category": str(row["category"] or "未分类"),
            "price": price,
            "quantity": quantity,
            "currency": str(row["currency"] or "unknown"),
            "market_type": str(row["market_type"] or "listing"),
            "listed_at": str(row["listed_at"]) if row["listed_at"] else None,
        })
    return normalized
