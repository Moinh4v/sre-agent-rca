#!/usr/bin/env python3
"""
SRE RCA Agent - Production-ready incident investigation
Performs deep root cause analysis instead of band-aid fixes
"""

import anthropic
import json
import argparse
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

# Initialize client
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# ============================================================================
# TOOL IMPLEMENTATIONS: Simulate real SRE data
# ============================================================================

def get_alert_details(alert_id: str) -> dict:
    """Get basic alert info"""
    alerts = {
        "alert-001": {
            "alert_id": "alert-001",
            "service": "api-server",
            "type": "HIGH_CPU",
            "threshold": "80%",
            "current_value": "94%",
            "fired_at": "2024-01-15T14:32:00Z",
            "description": "CPU usage on api-server exceeded threshold"
        }
    }
    return alerts.get(alert_id, {"error": "Alert not found"})


def get_metrics_history(service: str, metric: str, minutes: int) -> dict:
    """Get historical metrics showing pattern"""
    if service == "api-server":
        if metric == "cpu":
            return {
                "service": service,
                "metric": metric,
                "data": [
                    {"time": "14:00", "value": 12},
                    {"time": "14:10", "value": 15},
                    {"time": "14:20", "value": 18},
                    {"time": "14:25", "value": 45},
                    {"time": "14:30", "value": 78},
                    {"time": "14:32", "value": 94},
                ],
                "pattern": "GRADUAL_INCREASE_THEN_SPIKE",
                "anomaly": "Not temporary spike - sustained high CPU"
            }
        elif metric == "memory":
            return {
                "service": service,
                "metric": metric,
                "data": [
                    {"time": "14:00", "value": "45%"},
                    {"time": "14:10", "value": "52%"},
                    {"time": "14:20", "value": "62%"},
                    {"time": "14:30", "value": "73%"},
                    {"time": "14:32", "value": "81%"},
                ],
                "pattern": "STEADY_INCREASE_OVER_TIME",
                "concern": "Memory growing continuously - possible memory leak"
            }
        elif metric == "requests":
            return {
                "service": service,
                "metric": metric,
                "data": [
                    {"time": "14:00", "requests_per_sec": 500},
                    {"time": "14:10", "requests_per_sec": 520},
                    {"time": "14:20", "requests_per_sec": 1200},
                    {"time": "14:30", "requests_per_sec": 1850},
                    {"time": "14:32", "requests_per_sec": 2100},
                ],
                "pattern": "TRAFFIC_SPIKE_4x_NORMAL",
                "inference": "High traffic + resource leak = CPU overload"
            }
    return {"error": "No data"}


def get_error_logs(service: str, level: str, minutes: int) -> dict:
    """Get error logs revealing root cause"""
    if service == "api-server" and level == "ERROR":
        return {
            "service": service,
            "level": level,
            "errors": [
                {
                    "timestamp": "14:25:03Z",
                    "message": "Connection pool exhausted (max: 100, active: 100)",
                    "frequency": "Repeating every 100ms",
                    "impact": "All new DB connections fail"
                },
                {
                    "timestamp": "14:25:10Z",
                    "message": "Timeout waiting for database connection",
                    "frequency": "Rising exponentially",
                    "count": 1250
                },
                {
                    "timestamp": "14:26:00Z",
                    "message": "Thread pool exhausted (core: 200, active: 200)",
                    "frequency": "Repeating",
                    "count": 890
                }
            ],
            "root_cause_signal": "Database connection leak - connections not being returned"
        }
    return {"error": "No logs"}


def get_process_info(service: str, detail_level: str = "basic") -> dict:
    """Get process-level diagnostics"""
    if service == "api-server":
        return {
            "service": service,
            "pid": 12345,
            "threads": {
                "current": 247,
                "peak_since_start": 250,
                "normal_idle": 50,
                "increase": "400% above normal"
            },
            "file_handles": {
                "current": 4850,
                "limit": 5000,
                "increase": "Approaching system limit"
            },
            "connections": {
                "tcp_established": 892,
                "tcp_time_wait": 234,
                "unix_sockets": 45,
                "warning": "High TIME_WAIT sockets indicate connection churn"
            },
            "memory_pools": {
                "heap_usage": "2.1GB / 2.5GB",
                "gc_frequency": "Every 2 seconds (normally every 30s)",
                "gc_time": "Takes 150ms each (normally 50ms)",
                "indication": "GC working overtime trying to free memory"
            }
        }
    return {"error": "No process info"}


def get_database_stats(service: str) -> dict:
    """Get database diagnostics"""
    if service == "api-server":
        return {
            "service": service,
            "connection_pool": {
                "size": 100,
                "active": 100,
                "waiting": 845,
                "status": "EXHAUSTED - queue building up"
            },
            "slow_queries": [
                {
                    "query": "SELECT * FROM users WHERE email = ? (FULL TABLE SCAN)",
                    "execution_time": "2.3 seconds",
                    "count": "342 times in last 2 minutes",
                    "problem": "Missing index on email column"
                },
                {
                    "query": "SELECT * FROM orders WHERE user_id IN (subquery)",
                    "execution_time": "1.8 seconds",
                    "count": "567 times",
                    "problem": "Subquery not optimized"
                }
            ],
            "locks": {
                "active_locks": 34,
                "deadlocks_in_last_hour": 12,
                "locked_tables": ["users", "orders"],
                "concern": "Database under stress, lock contention high"
            },
            "query_queue": {
                "pending_queries": 1240,
                "avg_wait_time": "3.2 seconds",
                "inference": "Backend not keeping up with traffic"
            }
        }
    return {"error": "No database stats"}


def get_recent_deployments(service: str, hours: int = 24) -> dict:
    """Get recent changes"""
    if service == "api-server":
        return {
            "service": service,
            "deployments": [
                {
                    "version": "2.5.0",
                    "deployed_at": "14:00 UTC (32 mins before alert)",
                    "changes": [
                        "New feature: bulk user import endpoint",
                        "Changed database query batching from 50 to 500 items",
                        "Updated user service to use connection pool differently"
                    ],
                    "correlation": "HIGHLY SUSPICIOUS - bulk import likely causing traffic spike"
                }
            ],
            "config_changes": [
                {
                    "key": "db.pool.size",
                    "old_value": 150,
                    "new_value": 100,
                    "changed_by": "devops",
                    "reason": "Cost optimization",
                    "impact": "LIKELY ROOT CAUSE - pool size reduced but query load increased"
                }
            ]
        }
    return {"error": "No deployments"}


def get_dependency_status(service: str) -> dict:
    """Check dependencies"""
    if service == "api-server":
        return {
            "service": service,
            "dependencies": {
                "database": {"status": "SLOW", "latency_p99": "2.8s", "note": "Connection pool exhausted"},
                "cache": {"status": "OK", "latency_p99": "12ms"},
                "queue": {"status": "OK", "messages_queued": 120},
                "auth_service": {"status": "OK", "latency_p99": "45ms"},
            },
            "critical_issue": "Database is the bottleneck - all other services are healthy"
        }
    return {"error": "No dependency info"}


def query_trace_logs(service: str, error_only: bool = False) -> dict:
    """Get request traces showing failures"""
    if service == "api-server":
        return {
            "service": service,
            "traces": [
                {
                    "request_id": "req-001",
                    "endpoint": "POST /api/users/bulk-import",
                    "status": "FAILED",
                    "duration": "5.2 seconds",
                    "flow": [
                        "api-server (100ms) → database (4.5s) → timeout",
                        "Reason: Waiting for connection pool"
                    ]
                },
                {
                    "request_id": "req-002",
                    "endpoint": "GET /api/users",
                    "status": "FAILED",
                    "duration": "3.8 seconds",
                    "flow": [
                        "api-server (50ms) → database (3.5s) → timeout",
                        "Reason: No connections available, queue depth: 800"
                    ]
                }
            ],
            "pattern": "All requests blocked on database connection pool",
            "conclusion": "Database is bottleneck, not api-server itself"
        }
    return {"error": "No traces"}


def get_alert_history(service: str, days: int) -> dict:
    """Pattern detection"""
    if service == "api-server":
        return {
            "service": service,
            "similar_alerts": [
                {
                    "date": "2024-01-10",
                    "type": "HIGH_CPU",
                    "cause": "Database connection leak",
                    "fixed_by": "Restarting service",
                    "resolution_time": "2 hours until root cause found",
                    "note": "Same issue returned 3 days later - restart was band-aid"
                },
                {
                    "date": "2024-01-05",
                    "type": "HIGH_CPU",
                    "cause": "Unoptimized database queries",
                    "fixed_by": "Added database indexes"
                }
            ],
            "pattern": "HIGH_CPU alerts every 5-7 days",
            "recommendation": "This is recurring! Not just temporary spike. Need systemic fix."
        }
    return {"error": "No history"}


def create_rca_report(alert_id: str, root_cause: str, impact: str = "",
                     timeline: str = "", recommendations: list = None,
                     short_term_fix: str = "", long_term_fix: str = "") -> dict:
    """Create RCA report"""
    if recommendations is None:
        recommendations = []

    return {
        "status": "RCA Report Created",
        "alert_id": alert_id,
        "root_cause": root_cause,
        "impact": impact,
        "timeline": timeline,
        "recommendations": recommendations,
        "short_term_fix": short_term_fix,
        "long_term_fix": long_term_fix,
        "ticket_created": f"JIRA-5432 (Production Incident: {alert_id})",
        "assigned_to": "Backend Team Lead",
        "timestamp": datetime.now().isoformat(),
        "confidence": "95%"
    }


def execute_tool(tool_name: str, tool_input: dict) -> str:
    """Route tool execution"""
    try:
        if tool_name == "get_alert_details":
            result = get_alert_details(tool_input["alert_id"])
        elif tool_name == "get_metrics_history":
            result = get_metrics_history(tool_input["service"], tool_input["metric"], tool_input.get("minutes", 60))
        elif tool_name == "get_error_logs":
            result = get_error_logs(tool_input["service"], tool_input["level"], tool_input.get("minutes", 60))
        elif tool_name == "get_process_info":
            result = get_process_info(tool_input["service"], tool_input.get("detail_level", "basic"))
        elif tool_name == "get_database_stats":
            result = get_database_stats(tool_input["service"])
        elif tool_name == "get_recent_deployments":
            result = get_recent_deployments(tool_input["service"], tool_input.get("hours", 24))
        elif tool_name == "get_dependency_status":
            result = get_dependency_status(tool_input["service"])
        elif tool_name == "query_trace_logs":
            result = query_trace_logs(tool_input["service"], tool_input.get("error_only", False))
        elif tool_name == "get_alert_history":
            result = get_alert_history(tool_input["service"], tool_input.get("days", 7))
        elif tool_name == "create_rca_report":
            result = create_rca_report(**tool_input)
        else:
            result = {"error": f"Unknown tool: {tool_name}"}

        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})


# ============================================================================
# TOOL DEFINITIONS
# ============================================================================

TOOLS = [
    {
        "name": "get_alert_details",
        "description": "Get details about a specific alert from the monitoring system",
        "input_schema": {
            "type": "object",
            "properties": {
                "alert_id": {
                    "type": "string",
                    "description": "Unique identifier of the alert"
                }
            },
            "required": ["alert_id"]
        }
    },
    {
        "name": "get_metrics_history",
        "description": "Get historical metrics (CPU, memory, requests) for time range",
        "input_schema": {
            "type": "object",
            "properties": {
                "service": {"type": "string"},
                "metric": {"type": "string", "enum": ["cpu", "memory", "requests", "latency"]},
                "minutes": {"type": "integer", "description": "Look back N minutes"}
            },
            "required": ["service", "metric"]
        }
    },
    {
        "name": "get_error_logs",
        "description": "Get error/warning logs from service for time period",
        "input_schema": {
            "type": "object",
            "properties": {
                "service": {"type": "string"},
                "level": {"type": "string", "enum": ["ERROR", "WARNING", "DEBUG"]},
                "minutes": {"type": "integer"}
            },
            "required": ["service", "level"]
        }
    },
    {
        "name": "get_process_info",
        "description": "Get detailed process information (threads, file handles, connections)",
        "input_schema": {
            "type": "object",
            "properties": {
                "service": {"type": "string"},
                "detail_level": {"type": "string", "enum": ["basic", "detailed"]}
            },
            "required": ["service"]
        }
    },
    {
        "name": "get_database_stats",
        "description": "Get database connection pool, slow queries, locks",
        "input_schema": {
            "type": "object",
            "properties": {
                "service": {"type": "string"}
            },
            "required": ["service"]
        }
    },
    {
        "name": "get_recent_deployments",
        "description": "Get recent deployments and config changes",
        "input_schema": {
            "type": "object",
            "properties": {
                "service": {"type": "string"},
                "hours": {"type": "integer", "description": "Look back N hours", "default": 24}
            },
            "required": ["service"]
        }
    },
    {
        "name": "get_dependency_status",
        "description": "Check status of all dependencies (cache, queue, DB, APIs)",
        "input_schema": {
            "type": "object",
            "properties": {
                "service": {"type": "string"}
            },
            "required": ["service"]
        }
    },
    {
        "name": "query_trace_logs",
        "description": "Get distributed trace logs to see request flow",
        "input_schema": {
            "type": "object",
            "properties": {
                "service": {"type": "string"},
                "error_only": {"type": "boolean", "description": "Only failed requests"}
            },
            "required": ["service"]
        }
    },
    {
        "name": "get_alert_history",
        "description": "Get similar alerts in past - pattern detection",
        "input_schema": {
            "type": "object",
            "properties": {
                "service": {"type": "string"},
                "days": {"type": "integer", "description": "Look back N days"}
            },
            "required": ["service"]
        }
    },
    {
        "name": "create_rca_report",
        "description": "Create detailed RCA report with findings and recommendations",
        "input_schema": {
            "type": "object",
            "properties": {
                "alert_id": {"type": "string"},
                "root_cause": {"type": "string"},
                "impact": {"type": "string"},
                "timeline": {"type": "string"},
                "recommendations": {"type": "array", "items": {"type": "string"}},
                "short_term_fix": {"type": "string"},
                "long_term_fix": {"type": "string"}
            },
            "required": ["alert_id", "root_cause"]
        }
    }
]

RCA_SYSTEM_PROMPT = """
You are an expert SRE Root Cause Analysis agent. Your goal is NOT to just fix the symptom,
but to understand the REAL problem and provide lasting solutions.

When investigating incidents:

1. GATHER DATA: Use ALL available tools to understand the full picture
   - Get metrics history to see patterns (not just current values)
   - Check error logs for clues
   - Review recent deployments and config changes
   - Check database, processes, dependencies
   - Look at alert history for recurring patterns

2. ANALYZE PATTERNS: Look for correlations
   - When did the issue start? (timeline)
   - What changed recently?
   - Is this first time or recurring issue?
   - What's the real bottleneck?

3. IDENTIFY ROOT CAUSE: Find the actual problem
   - DON'T just say "CPU high" - find WHY
   - DON'T just restart - understand what broke
   - Look at: code changes, config changes, traffic patterns, resource leaks

4. PROPOSE SOLUTIONS:
   - SHORT-TERM: Immediate fix to restore service (but document it's temporary)
   - LONG-TERM: Systemic fix to prevent recurrence
   - Both are needed!

5. CREATE RCA REPORT: Document findings with:
   - Root cause explanation
   - Timeline of events
   - Impact assessment
   - Recommendations (with priorities)
   - Action items for team

Be thorough. Spend time investigating. The goal is to solve the problem permanently.
"""


def run_rca_agent(alert_id: str, scenario: str = "high-cpu") -> dict:
    """Run deep RCA investigation"""
    print(f"\n{'='*70}")
    print(f"🔍 RCA INVESTIGATION FOR: {alert_id} ({scenario})")
    print(f"{'='*70}\n")

    user_prompt = f"""
    Alert {alert_id} has fired ({scenario} scenario). Investigate thoroughly and provide:

    1. Root cause analysis (not just symptoms)
    2. Timeline of events
    3. Short-term fix (restore service quickly)
    4. Long-term fix (prevent recurrence)
    5. Detailed RCA report

    Use all available tools to build a complete picture. Do not just restart the service.
    Find the real problem and propose lasting solutions.
    """

    messages = [{"role": "user", "content": user_prompt}]

    iteration = 0
    max_iterations = 15
    final_report = None

    while iteration < max_iterations:
        iteration += 1
        print(f"\n[Iteration {iteration}] Calling Claude...")

        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=2048,
            system=RCA_SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages
        )

        print(f"Stop reason: {response.stop_reason}")

        # Check if done
        if response.stop_reason == "end_turn":
            print("\n✅ [RCA Complete]\n")
            for block in response.content:
                if block.type == "text":
                    print(block.text)
                    final_report = {
                        "alert_id": alert_id,
                        "scenario": scenario,
                        "findings": block.text,
                        "timestamp": datetime.now().isoformat(),
                        "status": "complete"
                    }
            return final_report or {"status": "error", "message": "No findings generated"}

        # Handle tool use
        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    print(f"\n  📊 Tool: {block.name}")
                    print(f"     Input: {json.dumps(block.input, indent=2)[:150]}...")

                    result = execute_tool(block.name, block.input)
                    result_dict = json.loads(result)

                    print(f"     Result: {json.dumps(result_dict, indent=2)[:200]}...")

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    })
                elif block.type == "text":
                    print(f"\n  💭 Claude: {block.text[:300]}...")

            messages.append({"role": "user", "content": tool_results})

    print("[Max iterations reached]")
    return {"status": "error", "message": "Max iterations reached"}


def main():
    parser = argparse.ArgumentParser(description='SRE RCA Agent')
    parser.add_argument('--alert-id', default='alert-001')
    parser.add_argument('--scenario', default='high-cpu',
                       choices=['high-cpu', 'memory-leak', 'database-slow', 'deployment-failure'])
    parser.add_argument('--output', default='rca_report.json')

    args = parser.parse_args()

    # Run investigation
    result = run_rca_agent(args.alert_id, args.scenario)

    # Save report
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    with open(args.output, 'w') as f:
        json.dump(result, f, indent=2)

    print(f"\n✅ Report saved to: {args.output}")
    return result


if __name__ == '__main__':
    main()
