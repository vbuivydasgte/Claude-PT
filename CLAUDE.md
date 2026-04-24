# CLAUDE.md — Project Guide for Claude Code

## Project Overview

Task Manager — a full-stack system consisting of:

- **C# ASP.NET Core Web API** (CRUD + API-Key auth)
- **Python MCP Server** (bridges Claude Code ↔ the API)
- **Claude Code productivity tools** (skills, sub-agents, hooks)

---

## Repository Structure

```
Claude-PT/                     ← solution root
├── Claude-PT/                 ← C# ASP.NET Core project (net10.0)
│   ├── Controllers/
│   │   └── TasksController.cs
│   ├── Middleware/
│   │   └── ApiKeyMiddleware.cs
│   ├── Models/
│   │   └── TaskItem.cs
│   ├── Services/
│   │   └── TaskStore.cs
│   ├── Program.cs
│   └── appsettings.json       ← ApiKey stored here (dev only)
├── mcp-server/
│   ├── server.py              ← MCP server (stdio transport)
│   └── requirements.txt
├── hooks/
│   ├── pre_edit.py            ← Secret detection before edits
│   └── post_edit.py           ← ruff / black / pytest after edits
└── .claude/
    ├── settings.json          ← Hook wiring
    ├── commands/
    │   ├── git-commit.md      ← /git-commit skill
    │   └── add-test.md        ← /add-test skill
    └── agents/
        ├── code-reviewer.md   ← code-reviewer sub-agent
        └── test-writer.md     ← test-writer sub-agent
```

---

## Development Workflow

### 1 — Start the C# API

```bash
cd Claude-PT
dotnet run
# API listens on http://localhost:5000
# Scalar UI at http://localhost:5000/scalar
```

### 2 — Install & start the MCP server

```bash
cd mcp-server
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
python server.py
```

### 3 — Register MCP server in Claude Code

Add to your Claude Code MCP config (`~/.claude/claude_desktop_config.json` or project-level):

```json
{
  "mcpServers": {
    "task-manager": {
      "command": "python",
      "args": ["mcp-server/server.py"],
      "env": {
        "TASK_API_URL": "http://localhost:5000",
        "TASK_API_KEY": "task-api-secret-key-2024"
      }
    }
  }
}
```

---

## API Key

- **Header:** `X-API-Key`
- **Default value:** `task-api-secret-key-2024` (set in `appsettings.json`)
- **Production:** override via environment variable `ApiKey=<your-secret>`

---

## MCP Capabilities

| Type     | Name                | Description                             |
| -------- | ------------------- | --------------------------------------- |
| Tool     | get_all_tasks       | List every task                         |
| Tool     | get_task            | Get task by ID                          |
| Tool     | add_task            | Create a new task                       |
| Tool     | update_task         | Update an existing task                 |
| Tool     | delete_task         | Delete a task                           |
| Resource | tasks://all         | All tasks                               |
| Resource | tasks://completed   | Done tasks                              |
| Resource | tasks://in-progress | Active tasks                            |
| Resource | tasks://today       | Tasks due today                         |
| Prompt   | daily-plan          | Top-3 priority tasks for a daily plan   |
| Prompt   | prioritize-tasks    | Suggested priority order for open tasks |

---

## Skills (Slash Commands)

| Command     | File                           | Purpose                   |
| ----------- | ------------------------------ | ------------------------- |
| /git-commit | .claude/commands/git-commit.md | Generate a commit message |
| /add-test   | .claude/commands/add-test.md   | Create a test skeleton    |

---

## Sub-agents

| Agent         | File                            | Purpose                         |
| ------------- | ------------------------------- | ------------------------------- |
| code-reviewer | .claude/agents/code-reviewer.md | Security + quality code review  |
| test-writer   | .claude/agents/test-writer.md   | Write comprehensive test suites |

---

## Hooks

| Hook      | File               | Trigger                     | Action                               |
| --------- | ------------------ | --------------------------- | ------------------------------------ |
| Pre-edit  | hooks/pre_edit.py  | Before Write/Edit/MultiEdit | Block if secrets detected            |
| Post-edit | hooks/post_edit.py | After Write/Edit/MultiEdit  | Run ruff, black, pytest on .py files |

---

## Build & Test

```bash
# C# build
cd Claude-PT && dotnet build

# Python lint (mcp-server)
ruff check mcp-server/
black --check mcp-server/
```
