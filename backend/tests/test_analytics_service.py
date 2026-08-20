from datetime import datetime, timedelta, timezone
from unittest.mock import Mock

from backend.services.analytics.trends import AnalyticsService


def sample_articles():
    now = datetime.now(timezone.utc)
    return [
        {
            "article_id": "a1",
            "title": "OpenAI launches new model",
            "clean_content": "OpenAI releases a new model built with PyTorch and Python.",
            "source": "TechCrunch AI",
            "author": "Reporter One",
            "keywords": "openai, model, pytorch",
            "detected_language": "en",
            "published_date": (now - timedelta(hours=2)).isoformat().replace("+00:00", "Z"),
            "category": "AI Models",
        },
        {
            "article_id": "a2",
            "title": "PyTorch makes training easier",
            "clean_content": "PyTorch and Docker simplify deployment.",
            "source": "OpenAI Blog",
            "author": "Reporter Two",
            "keywords": "pytorch, docker",
            "detected_language": "en",
            "published_date": (now - timedelta(days=3)).isoformat().replace("+00:00", "Z"),
            "category": "Tooling",
        },
    ]


def test_compute_trends_and_full_analytics_are_consistent():
    articles = sample_articles()

    trends = AnalyticsService.compute_trends(articles, days=7)
    analytics = AnalyticsService.generate_full_analytics(articles, days=7)

    assert trends["total_articles"] == 2
    assert analytics["total_articles"] == 2
    assert analytics["trends"]["total_articles"] == 2
    assert len(analytics["source_distribution"]) == 2
    assert len(analytics["top_keywords"]) >= 2


def test_compute_top_tools_uses_article_text_not_hardcoded_list():
    tools = AnalyticsService.compute_top_tools(sample_articles(), top_n=5)

    tool_names = {tool["name"] for tool in tools}

    assert "OpenAI" in tool_names or "OPENAI" in tool_names
    assert any("PyTorch" in name or "PYTORCH" in name for name in tool_names)


def test_get_articles_per_day_all_time_omits_date_window():
    from backend.utils.postgres_client import PostgresClient

    client = PostgresClient(host="localhost", port=5432, user="user", password="pass", database="db")
    client.conn = Mock()
    cursor = Mock()
    cursor.__enter__ = Mock(return_value=cursor)
    cursor.__exit__ = Mock(return_value=False)
    client.conn.cursor.return_value = cursor

    client.get_articles_per_day(days=None)

    executed_sql = cursor.execute.call_args[0][0]
    assert "WHERE published_date" not in executed_sql
    assert "GROUP BY DATE(published_date)" in executed_sql


def test_get_articles_per_day_this_year_uses_calendar_year_filter():
    from backend.utils.postgres_client import PostgresClient

    client = PostgresClient(host="localhost", port=5432, user="user", password="pass", database="db")
    client.conn = Mock()
    cursor = Mock()
    cursor.__enter__ = Mock(return_value=cursor)
    cursor.__exit__ = Mock(return_value=False)
    client.conn.cursor.return_value = cursor

    client.get_articles_per_day(period="thisyear")

    executed_sql = cursor.execute.call_args[0][0]
    assert "date_trunc('year'" in executed_sql
    assert "INTERVAL '365 days'" not in executed_sql