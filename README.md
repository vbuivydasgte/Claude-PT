# Task Manager — MCP + C# API

A Task Manager system that wires Claude Code to a C# REST API through an MCP server.

## Architecture

```
[ Claude Code ]
      ↓
[ MCP Server (Python, stdio) ]
      ↓
[ C# ASP.NET Core Web API  — http://localhost:5000 ]
      ↓
[ In-memory store (TaskStore) ]
```

---

## Prerequisites

| Tool        | Version |
| ----------- | ------- |
| .NET SDK    | 10.0+   |
| Python      | 3.11+   |
| Claude Code | latest  |

---

## Installation

### 1. Clone / open the project

```bash
cd Claude-PT
```

### 2. Restore & build the C# API

```bash
cd Claude-PT
dotnet restore
dotnet build
```

### 3. Install Python dependencies

```bash
cd mcp-server
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

---

## Configuration

### API Key

The API key is stored in `Claude-PT/appsettings.json`:

```json
{
  "ApiKey": "task-api-secret-key-2024"
}
```

For production, set the `ApiKey` environment variable instead of modifying the file.

### MCP Server environment

| Variable     | Default                  | Purpose                 |
| ------------ | ------------------------ | ----------------------- |
| TASK_API_URL | http://localhost:5000    | Base URL of the C# API  |
| TASK_API_KEY | task-api-secret-key-2024 | API key sent in headers |

---

## Running the System

### Step 1 — Start the C# API

```bash
cd Claude-PT
dotnet run
```

The API starts on `http://localhost:5000`.  
Scalar (API docs UI) is available at **http://localhost:5000/scalar** in Development mode.

### Step 2 — Register the MCP server with Claude Code

Add this to your Claude Code MCP configuration file:

```json
{
  "mcpServers": {
    "task-manager": {
      "command": "python",
      "args": ["mcp-server/server.py"],
      "cwd": "/absolute/path/to/Claude-PT",
      "env": {
        "TASK_API_URL": "http://localhost:5000",
        "TASK_API_KEY": "task-api-secret-key-2024"
      }
    }
  }
}
```

### Step 3 — Use Claude Code

Claude Code can now manage tasks:

```
> Use add_task to create "Finish MCP integration" with priority 5
> Use get_all_tasks to list everything
> Run the daily-plan prompt
```

---

## API Reference

All requests require the header: `X-API-Key: task-api-secret-key-2024`

| Method | Endpoint    | Description       |
| ------ | ----------- | ----------------- |
| GET    | /tasks      | List all tasks    |
| GET    | /tasks/{id} | Get task by ID    |
| POST   | /tasks      | Create a new task |
| PUT    | /tasks/{id} | Update a task     |
| DELETE | /tasks/{id} | Delete a task     |

### Task model

```json
{
  "id": 1,
  "title": "string (required)",
  "description": "string",
  "status": "Todo | InProgress | Done",
  "priority": 3,
  "dueDate": "2024-12-31T00:00:00Z",
  "createdAt": "2024-01-01T00:00:00Z"
}
```

---

## Claude Code Skills

| Command     | Usage                                   |
| ----------- | --------------------------------------- |
| /git-commit | Generates a conventional commit message |
| /add-test   | Creates a unit-test skeleton for a file |

## Sub-agents

| Agent         | Usage                                             |
| ------------- | ------------------------------------------------- |
| code-reviewer | Ask it to review any file for quality & security  |
| test-writer   | Ask it to write full test suites for source files |

## Hooks

- **Pre-edit** — blocks edits that contain hardcoded secrets/API keys
- **Post-edit** — runs `ruff`, `black`, and `pytest` on changed Python files

---

## Troubleshooting

| Problem                         | Solution                                                                         |
| ------------------------------- | -------------------------------------------------------------------------------- |
| 401 from API                    | Add `X-API-Key` header with the correct key                                      |
| MCP server can't reach API      | Ensure the C# API is running and `TASK_API_URL` is correct                       |
| NuGet restore fails (corp feed) | Run `dotnet restore -s https://api.nuget.org/v3/index.json`                      |
| Scalar UI not showing           | Only available in Development environment (`ASPNETCORE_ENVIRONMENT=Development`) |
