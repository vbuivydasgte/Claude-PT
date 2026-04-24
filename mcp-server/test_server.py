"""pytest tests for mcp-server/server.py."""

import sys
import os
from unittest.mock import MagicMock, patch

import pytest

# Allow importing server.py from the same directory.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import server


# ── _fmt_task ──────────────────────────────────────────────────────────────────

# Happy path: fully populated task is formatted with all fields.
def test_fmt_task_full():
    task = {"id": 1, "title": "My Task", "status": "Todo", "priority": 3, "dueDate": "2024-12-31T00:00:00Z"}

    result = server._fmt_task(task)

    assert "ID=1" in result
    assert "My Task" in result
    assert "status=Todo" in result
    assert "priority=3" in result
    assert "2024-12-31T00:00:00Z" in result


# Edge case: missing dueDate falls back to the em-dash placeholder.
def test_fmt_task_no_due_date():
    task = {"id": 2, "title": "No Due", "status": "Done", "priority": 5}

    result = server._fmt_task(task)

    assert "due=—" in result


# ── call_tool ──────────────────────────────────────────────────────────────────

# Happy path: get_all_tasks returns formatted lines for each task.
@pytest.mark.asyncio
async def test_call_tool_get_all_tasks_returns_formatted_tasks():
    mock_resp = MagicMock()
    mock_resp.raise_for_status = MagicMock()
    mock_resp.json.return_value = [
        {"id": 1, "title": "T1", "status": "Todo", "priority": 3},
        {"id": 2, "title": "T2", "status": "Done", "priority": 5},
    ]
    mock_client = MagicMock()
    mock_client.__enter__ = MagicMock(return_value=mock_client)
    mock_client.__exit__ = MagicMock(return_value=False)
    mock_client.get.return_value = mock_resp

    with patch.object(server, "_client", return_value=mock_client):
        result = await server.call_tool("get_all_tasks", {})

    assert len(result) == 1
    assert "T1" in result[0].text
    assert "T2" in result[0].text


# Edge case: get_all_tasks with empty list returns "No tasks found."
@pytest.mark.asyncio
async def test_call_tool_get_all_tasks_empty():
    mock_resp = MagicMock()
    mock_resp.raise_for_status = MagicMock()
    mock_resp.json.return_value = []
    mock_client = MagicMock()
    mock_client.__enter__ = MagicMock(return_value=mock_client)
    mock_client.__exit__ = MagicMock(return_value=False)
    mock_client.get.return_value = mock_resp

    with patch.object(server, "_client", return_value=mock_client):
        result = await server.call_tool("get_all_tasks", {})

    assert result[0].text == "No tasks found."


# Failure: unknown tool name returns an "Unknown tool" message.
@pytest.mark.asyncio
async def test_call_tool_unknown_tool():
    mock_client = MagicMock()
    mock_client.__enter__ = MagicMock(return_value=mock_client)
    mock_client.__exit__ = MagicMock(return_value=False)

    with patch.object(server, "_client", return_value=mock_client):
        result = await server.call_tool("nonexistent_tool", {})

    assert "Unknown tool" in result[0].text


# ── read_resource ──────────────────────────────────────────────────────────────

# Happy path: tasks://completed filters to only Done tasks.
@pytest.mark.asyncio
async def test_read_resource_completed_filters_done():
    tasks = [
        {"id": 1, "title": "A", "status": "Done", "priority": 1},
        {"id": 2, "title": "B", "status": "Todo", "priority": 2},
    ]
    mock_resp = MagicMock()
    mock_resp.raise_for_status = MagicMock()
    mock_resp.json.return_value = tasks
    mock_client = MagicMock()
    mock_client.__enter__ = MagicMock(return_value=mock_client)
    mock_client.__exit__ = MagicMock(return_value=False)
    mock_client.get.return_value = mock_resp

    with patch.object(server, "_client", return_value=mock_client):
        result = await server.read_resource("tasks://completed")

    assert "A" in result
    assert "B" not in result


# Edge case: tasks://all with no tasks returns "No tasks."
@pytest.mark.asyncio
async def test_read_resource_all_empty():
    mock_resp = MagicMock()
    mock_resp.raise_for_status = MagicMock()
    mock_resp.json.return_value = []
    mock_client = MagicMock()
    mock_client.__enter__ = MagicMock(return_value=mock_client)
    mock_client.__exit__ = MagicMock(return_value=False)
    mock_client.get.return_value = mock_resp

    with patch.object(server, "_client", return_value=mock_client):
        result = await server.read_resource("tasks://all")

    assert result == "No tasks."


# Failure: unknown resource URI returns an "Unknown resource" message.
@pytest.mark.asyncio
async def test_read_resource_unknown_uri():
    mock_resp = MagicMock()
    mock_resp.raise_for_status = MagicMock()
    mock_resp.json.return_value = []
    mock_client = MagicMock()
    mock_client.__enter__ = MagicMock(return_value=mock_client)
    mock_client.__exit__ = MagicMock(return_value=False)
    mock_client.get.return_value = mock_resp

    with patch.object(server, "_client", return_value=mock_client):
        result = await server.read_resource("tasks://unknown")

    assert "Unknown resource" in result
