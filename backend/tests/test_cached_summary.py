"""Regression tests for summary aggregation across cache hits and misses."""
import json
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import main


class CachedSummaryTest(unittest.IsolatedAsyncioTestCase):
    async def run_pipeline(self, cache_results, fresh_result=None):
        claims = [{"id": str(i), "claim": f"Example claim {i}"} for i in range(len(cache_results))]
        cache = Mock()
        cache.get.side_effect = cache_results
        with (
            patch.object(main, "claim_cache", cache),
            patch.object(main, "extract_claims", AsyncMock(return_value=claims)),
            patch.object(main, "search_evidence", AsyncMock(return_value=[])),
            patch.object(main, "rank_evidence", Mock(return_value=[])),
            patch.object(main, "verify_claim", AsyncMock(return_value=fresh_result)),
            patch.object(main, "detect_ai_text", AsyncMock(return_value={})),
            patch.object(main, "generate_fusion_report", Mock(return_value={})),
        ):
            events = [
                json.loads(event.removeprefix("data: "))
                async for event in main.pipeline_stream(SimpleNamespace(text="Example claims", url=None))
            ]
        self.assertFalse([event for event in events if event["step"] == "error"], events)
        return next(event["summary"] for event in events if event["step"] == "done")

    async def test_all_cached(self):
        summary = await self.run_pipeline([
            {"verdict": "TRUE", "confidence": 90, "citations": [{"url": "https://www.example.org/a"}]},
            {"verdict": "FALSE", "confidence": 70, "citations": [{"url": "https://example.org/b"}]},
        ])
        self.assertEqual(summary["averageConfidence"], 80)
        self.assertEqual(summary["overallScore"], 80)
        self.assertEqual(sum(x["count"] for x in summary["confidenceDistribution"]), 2)
        self.assertEqual(summary["topSources"], [{"name": "example.org", "count": 2}])

    async def test_mixed_cache_and_fresh(self):
        summary = await self.run_pipeline([
            {"verdict": "TRUE", "confidence": 60, "citations": [{"url": "https://example.org/a"}]},
            None,
        ], {"verdict": "TRUE", "confidence": 100, "citations": [{"url": "https://example.net/b"}]})
        self.assertEqual(summary["averageConfidence"], 80)
        self.assertEqual(sum(x["count"] for x in summary["confidenceDistribution"]), 2)
        self.assertEqual({x["name"]: x["count"] for x in summary["topSources"]},
                         {"example.org": 1, "example.net": 1})


if __name__ == "__main__":
    unittest.main()
