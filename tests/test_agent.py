#!/usr/bin/env python3
"""
Unit tests for RCA Agent
"""

import pytest
import json
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from agent.rca_agent import (
    get_alert_details,
    get_metrics_history,
    get_error_logs,
    get_database_stats,
    get_recent_deployments,
    execute_tool
)


class TestToolFunctions:
    """Test individual tool functions"""

    def test_get_alert_details(self):
        """Test alert details retrieval"""
        result = get_alert_details("alert-001")
        assert result["alert_id"] == "alert-001"
        assert result["service"] == "api-server"
        assert result["type"] == "HIGH_CPU"

    def test_get_alert_details_not_found(self):
        """Test alert not found"""
        result = get_alert_details("alert-999")
        assert "error" in result

    def test_get_metrics_history_cpu(self):
        """Test CPU metrics history"""
        result = get_metrics_history("api-server", "cpu", 60)
        assert result["metric"] == "cpu"
        assert len(result["data"]) > 0
        assert "pattern" in result

    def test_get_metrics_history_memory(self):
        """Test memory metrics history"""
        result = get_metrics_history("api-server", "memory", 60)
        assert result["metric"] == "memory"
        assert "concern" in result

    def test_get_metrics_history_requests(self):
        """Test request metrics history"""
        result = get_metrics_history("api-server", "requests", 60)
        assert result["metric"] == "requests"
        assert "pattern" in result

    def test_get_error_logs(self):
        """Test error log retrieval"""
        result = get_error_logs("api-server", "ERROR", 60)
        assert "errors" in result
        assert len(result["errors"]) > 0

    def test_get_database_stats(self):
        """Test database statistics"""
        result = get_database_stats("api-server")
        assert "connection_pool" in result
        assert result["connection_pool"]["status"] == "EXHAUSTED - queue building up"

    def test_get_recent_deployments(self):
        """Test recent deployments"""
        result = get_recent_deployments("api-server")
        assert "deployments" in result
        assert len(result["deployments"]) > 0

    def test_execute_tool_unknown(self):
        """Test executing unknown tool"""
        result_str = execute_tool("unknown_tool", {})
        result = json.loads(result_str)
        assert "error" in result


class TestRCAProcess:
    """Test RCA investigation process"""

    def test_agent_system_prompt_exists(self):
        """Verify system prompt is defined"""
        from agent.rca_agent import RCA_SYSTEM_PROMPT
        assert len(RCA_SYSTEM_PROMPT) > 0
        assert "root cause" in RCA_SYSTEM_PROMPT.lower()

    def test_tools_defined(self):
        """Verify all tools are defined"""
        from agent.rca_agent import TOOLS
        assert len(TOOLS) > 0
        tool_names = [tool["name"] for tool in TOOLS]
        assert "get_alert_details" in tool_names
        assert "create_rca_report" in tool_names


def test_correlation_logic():
    """Test correlation between metrics and deployments"""
    metrics = get_metrics_history("api-server", "requests", 60)
    deployments = get_recent_deployments("api-server")

    # Should see traffic spike coinciding with deployment
    assert metrics["pattern"] == "TRAFFIC_SPIKE_4x_NORMAL"
    assert deployments["deployments"][0]["correlation"] == "HIGHLY SUSPICIOUS - bulk import likely causing traffic spike"


def test_root_cause_indicators():
    """Test multiple indicators point to same root cause"""
    metrics = get_metrics_history("api-server", "memory", 60)
    errors = get_error_logs("api-server", "ERROR", 60)
    db_stats = get_database_stats("api-server")

    # All should indicate database connection issue
    assert "leak" in metrics["concern"].lower()
    assert "pool exhausted" in errors["root_cause_signal"].lower()
    assert "EXHAUSTED" in db_stats["connection_pool"]["status"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
