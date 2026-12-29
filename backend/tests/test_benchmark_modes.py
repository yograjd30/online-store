from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.search_service import _opensearch_search
from scripts.search_scorecard import evaluate_search_mode


@pytest.mark.asyncio
async def test_bm25_does_not_download_embedding():
    client = MagicMock()
    client.search.return_value = {"hits": {"hits": [], "total": {"value": 0}}}
    with patch("app.search_service.get_opensearch_client", return_value=client), patch(
        "app.search_service.get_embedding_async", new_callable=AsyncMock
    ) as embedding:
        result = await _opensearch_search(q="headphones", search_mode="bm25")
    embedding.assert_not_awaited()
    assert result["actual_search_mode"] == "bm25"


@pytest.mark.asyncio
async def test_scorecard_refuses_fallback():
    with patch("scripts.search_scorecard.search_hybrid", new_callable=AsyncMock) as search:
        search.return_value = {"actual_search_mode": "postgres", "hits": []}
        with pytest.raises(RuntimeError, match="Cannot compare vector"):
            await evaluate_search_mode("vector", [{"query": "test", "expected_sku_prefixes": ["EL"], "type": "test"}])
