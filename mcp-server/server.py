#!/usr/bin/env python3
"""MCP server for the Task Manager API."""

import json
import os
from datetime import datetime, timezone
from typing import Any

import httpx
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Resource,
    Tool,
    TextContent,
    Prompt,
    PromptArgument,
    GetPromptResult,
    PromptMessage,
)

# ── Configuration ──────────────────────────────────────────────────────────────
API_BASE_URL = os.getenv("TASK_API_URL", "http://localhost:5000")
API_KEY = os.getenv("TASK_API_KEY", "task-api-secret-key-2024")
HEADERS = {"X-API-Key": API_KEY, "Content-Type": "application/json"}

server = Server("task-manager-mcp")


# ── HTTP helpers ───────────────────────────────────────────────────────────────
def _client() -> httpx.Client:
    return httpx.Client(base_url=API_BASE_URL, headers=HEADERS, timeout=10)


# ── Tools ──────────────────────────────────────────────────────────────────────
@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="get_all_tasks",
            description="Retrieve every task from the Task Manager API.",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
        Tool(
            name="get_task",
            description="Retrieve a single task by its numeric ID.",
            inputSchema={
                "type": "object",
                "properties": {"id": {"type": "integer", "description": "Task ID"}},
                "required": ["id"],
            },
        ),
        Tool(
            name="add_task",
            description="Create a new task.",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Task title (required)"},
                    "description": {"type": "string"},
                    "status": {
                        "type": "string",
                        "enum": ["Todo", "InProgress", "Done"],
                        "default": "Todo",
                    },
                    "priority": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 5,
                        "default": 3,
                        "description": "Priority 1 (lowest) – 5 (highest)",
                    },
                    "dueDate": {
                        "type": "string",
                        "description": "ISO-8601 date-time, e.g. 2024-12-31T00:00:00Z",
                    },
                },
                "required": ["title"],
            },
        ),
        Tool(
            name="update_task",
            description="Update an existing task by ID.",
            inputSchema={
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "title": {"type": "string"},
                    "description": {"type": "string"},
                    "status": {
                        "type": "string",
                        "enum": ["Todo", "InProgress", "Done"],
                    },
                    "priority": {"type": "integer", "minimum": 1, "maximum": 5},
                    "dueDate": {"type": "string"},
                },
                "required": ["id", "title"],
            },
        ),
        Tool(
            name="delete_task",
            description="Delete a task by its numeric ID.",
            inputSchema={
                "type": "object",
                "properties": {"id": {"type": "integer"}},
                "required": ["id"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    def _json(data: Any) -> TextContent:
        return TextContent(type="text", text=json.dumps(data, indent=2))

    with _client() as client:
        if name == "get_all_tasks":
            resp = client.get("/tasks")
            resp.raise_for_status()
            return [_json(resp.json())]

        elif name == "get_task":
            task_id = arguments["id"]
            resp = client.get(f"/tasks/{task_id}")
            if resp.status_code == 404:
                return [_json({"error": f"Task {task_id} not found."})]
            resp.raise_for_status()
            return [_json(resp.json())]

        elif name == "add_task":
            resp = client.post("/tasks", json=arguments)
            resp.raise_for_status()
            return [_json(resp.json())]

        elif name == "update_task":
            task_id = arguments.pop("id")
            resp = client.put(f"/tasks/{task_id}", json=arguments)
            if resp.status_code == 404:
                return [_json({"error": f"Task {task_id} not found."})]
            resp.raise_for_status()
            return [_json(resp.json())]

        elif name == "delete_task":
            task_id = arguments["id"]
            resp = client.delete(f"/tasks/{task_id}")
            if resp.status_code == 404:
                return [_json({"error": f"Task {task_id} not found."})]
            resp.raise_for_status()
            return [_json({"deleted": task_id})]

        else:
            return [_json({"error": f"Unknown tool: {name}"})]


# ── Resources ──────────────────────────────────────────────────────────────────
@server.list_resources()
async def list_resources() -> list[Resource]:
    return [
        Resource(
            uri="tasks://all",
            name="All Tasks",
            description="Every task in the system.",
            mimeType="application/json",
        ),
        Resource(
            uri="tasks://completed",
            name="Completed Tasks",
            description="Tasks with status Done.",
            mimeType="application/json",
        ),
        Resource(
            uri="tasks://in-progress",
            name="In-Progress Tasks",
            description="Tasks currently being worked on.",
            mimeType="application/json",
        ),
        Resource(
            uri="tasks://today",
            name="Today's Tasks",
            description="Tasks due today.",
            mimeType="application/json",
        ),
    ]


@server.read_resource()
async def read_resource(uri: str) -> str:
    uri = str(uri)  # MCP library may pass AnyUrl object
    with _client() as client:
        resp = client.get("/tasks")
        resp.raise_for_status()
        tasks: list[dict] = resp.json()

    today = datetime.now().date().isoformat()  # local date (not UTC)

    if uri == "tasks://all":
        filtered = tasks
    elif uri == "tasks://completed":
        filtered = [t for t in tasks if t.get("status") == "Done"]
    elif uri == "tasks://in-progress":
        filtered = [t for t in tasks if t.get("status") == "InProgress"]
    elif uri == "tasks://today":
        filtered = [
            t for t in tasks
            if (t.get("dueDate") or "")[:10] == today
        ]
    else:
        return f"Unknown resource: {uri}"

    if not filtered:
        return json.dumps([], indent=2)
    return json.dumps(filtered, indent=2)


# ── Prompts ────────────────────────────────────────────────────────────────────
@server.list_prompts()
async def list_prompts() -> list[Prompt]:
    return [
        Prompt(
            name="daily-plan",
            description="Get the top 3 highest-priority open tasks for today's plan.",
            arguments=[],
        ),
        Prompt(
            name="prioritize-tasks",
            description="Review open tasks and suggest a prioritized order.",
            arguments=[],
        ),
    ]


@server.get_prompt()
async def get_prompt(name: str, arguments: dict[str, str] | None) -> GetPromptResult:
    with _client() as client:
        resp = client.get("/tasks")
        resp.raise_for_status()
        tasks: list[dict] = resp.json()

    if name == "daily-plan":
        open_tasks = [t for t in tasks if t.get("status") != "Done"]
        top3 = sorted(open_tasks, key=lambda t: -t.get("priority", 0))[:3]
        task_list = "\n".join(_fmt_task(t) for t in top3) or "No open tasks."
        message = (
            "Here are the top 3 highest-priority open tasks. "
            "Please create a concise daily plan around them:\n\n" + task_list
        )
        return GetPromptResult(
            description="Daily plan based on top-priority tasks",
            messages=[PromptMessage(role="user", content=TextContent(type="text", text=message))],
        )

    elif name == "prioritize-tasks":
        open_tasks = [t for t in tasks if t.get("status") != "Done"]
        task_list = "\n".join(_fmt_task(t) for t in open_tasks) or "No open tasks."
        message = (
            "Here are all open tasks. "
            "Please suggest a prioritized order, considering priority, due dates, and dependencies:\n\n"
            + task_list
        )
        return GetPromptResult(
            description="Prioritized order suggestion for open tasks",
            messages=[PromptMessage(role="user", content=TextContent(type="text", text=message))],
        )

    return GetPromptResult(
        description="Unknown prompt",
        messages=[PromptMessage(role="user", content=TextContent(type="text", text=f"Unknown prompt: {name}"))],
    )


# ── Entry point ────────────────────────────────────────────────────────────────
async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
