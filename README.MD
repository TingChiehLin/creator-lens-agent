# CreatorLens

CreatorLens is an AI agent designed to help content creators decide what to make next by analyzing how their past content performed.

For example, a creator could ask, “Which of my recent videos deserves a follow-up?” The goal is for CreatorLens to recommend a topic and explain which performance data supports that choice.

![Planned CreatorLens workflow. Claude selects a tool, Python retrieves video metrics, and Claude compares performance. If the evidence is insufficient, Claude selects another tool. Otherwise, it recommends a follow-up and explains why.](docs/images/creatorlens-workflow-cute.png)

## Development status

The Python backend uses FastAPI. The [health check](#api-reference) is available now. Content analysis and Claude integration are still in the design stage.

The [AI agent study notes](#ai-agent-study-notes) use the health check to illustrate **tool calling**, **the agent loop**, and **decision logic**.

## Quick start

Install [uv](https://docs.astral.sh/uv/) before you begin. The project requires Python 3.13 or later. [`.python-version`](backend/.python-version) pins the development environment to Python 3.14.4.

From the project root, run these commands to install the locked dependencies and start the development server.

```bash
cd backend
uv sync --locked
uv run --locked fastapi dev main.py
```

If port `8000` is already in use, append `--port 8001` to the last command and replace `8000` with `8001` in the URLs below.

Leave the server running and try the [health check](#api-reference) in a second terminal.

## API reference

The CreatorLens API lets a client, such as a web app or an agent tool, send HTTP requests to the backend and receive JSON responses.

| Local resource | URL |
| --- | --- |
| Base URL | `http://127.0.0.1:8000` |
| Interactive documentation | [Swagger UI](http://127.0.0.1:8000/docs) |
| OpenAPI schema | [`/openapi.json`](http://127.0.0.1:8000/openapi.json) |

### `GET /health`

Use this endpoint to check whether the API is reachable. It returns a fixed response without querying a database or calling an external service.

The request requires no authentication, query parameters, or request body.

**Example request**

The `-i` flag includes the HTTP status line and response headers in the output.

```bash
curl -i http://127.0.0.1:8000/health
```

**Response** · `200 OK` · `application/json`

```json
{
  "status": "ok",
  "app": "CreatorLens"
}
```

| Field | Type | Meaning |
| --- | --- | --- |
| `status` | String | The health check returns `"ok"` when the handler responds. |
| `app` | String | Identifies the responding application as `"CreatorLens"`. |

To try the request in a browser, open [Swagger UI](http://127.0.0.1:8000/docs), expand `GET /health`, and select **Try it out** followed by **Execute**.

## Project structure

| Path | Purpose |
| --- | --- |
| [`backend/main.py`](backend/main.py) | Creates the FastAPI app and defines `GET /health`. |
| [`backend/pyproject.toml`](backend/pyproject.toml) | Declares the Python version requirement and project dependencies. |
| [`backend/uv.lock`](backend/uv.lock) | Records the resolved dependency versions for reproducible installs. |
| `frontend/` | Empty directory reserved for the frontend. |

## AI agent study notes

> Is CreatorLens responding right now?

Reading the code tells you what the API *should* return. To answer *right now*, the agent needs to send a request and inspect the result.

```text
The user gives the agent a task.
    ↓
Claude identifies the goal. Does it need a tool?
    ├─ No → Answer the user directly.
    ↓ Yes
Claude selects a tool and supplies its arguments.
    ↓
Python validates the call, runs the tool, and returns the result.
    ↓
Claude reviews the result. Does it need another tool call?
    ├─ Yes → Go back to tool selection.
    ↓ No
Claude answers the user and ends the task.
```

### 1. Tool calling

The developer tells Claude which tools are available, what each one does, and which arguments it accepts. Claude chooses a tool, and Python runs it.

For example, we could wrap the health check in a tool called `check_health()` that takes no arguments.

| Step | What happens |
| --- | --- |
| Claude requests a tool call. | It selects `check_health` and passes `{}` as the arguments. |
| Python runs the tool. | It sends an HTTP `GET` request to `/health` on the local server. |
| Python returns the result. | It sends Claude the HTTP status code and response body, or error details if the connection fails. |

**Why use HTTP?** Calling [`health_check()`](backend/main.py) directly returns a Python dictionary even when the server is offline. Sending an HTTP request to `/health` tests whether the server is actually accepting requests.

### 2. The agent loop

After each tool call, Python adds the result to the conversation. Claude then decides whether to call another tool or answer the user. This cycle of deciding, acting, and observing is the **agent loop**.

Suppose the first request times out and the agent has one retry left. Claude can request another check. If the second request returns `200 OK` with `"status": "ok"`, Claude can stop and report the outcome.

> The first request timed out. CreatorLens passed the health check on the second attempt.

The Python code should set a timeout for each request and cap the total number of tool calls so the agent can't retry indefinitely.

### 3. Decision logic

| User question or tool result | Next step |
| --- | --- |
| “What does a health check do?” | Explain the concept without calling a tool. |
| “Is CreatorLens responding right now?” | Call `check_health()` to get a live result. |
| The API returns `200 OK` with the expected body. | Report that the health check passed and stop. |
| The request times out and no retries remain. | Describe the timeout and explain that the service's status is still unknown. |
| “Is the database healthy too?” | Explain that `/health` returns a fixed response and provides no information about the database. |

### Hands-on exercise

1. Follow the [quick start](#quick-start) to run a test server, then run the `curl` command in the [API reference](#api-reference).
2. Press `Ctrl+C` in the terminal running the test server, then repeat the same `curl` command.
3. Compare the results. Write a one-sentence reply the agent could give the user for each attempt.

If the second connection fails, what can the agent say with confidence? Which possible explanations would require more evidence?
