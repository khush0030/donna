# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

D.O.N.N.A. (Digital Operations Neural Network Assistant) — a Tony Stark-inspired AI voice assistant with two cooperating processes:

1. **MCP Server** (`server.py`) — FastMCP server exposing tools over SSE on port 8000
2. **Voice Agent** (`agent_donna.py`) — LiveKit Agents voice pipeline (STT → LLM → TTS) that consumes tools from the MCP server

Both must run simultaneously. The voice agent connects to `http://127.0.0.1:8000/sse`.

## Commands

```bash
uv sync                # Install dependencies into .venv
uv run donna           # Start MCP server (SSE on :8000) — must start first
uv run donna_voice     # Start LiveKit voice agent in dev mode
```

Entry points are defined in `pyproject.toml` under `[project.scripts]`:
- `donna` → `server:main`
- `donna_voice` → `agent_donna:dev`

## Architecture

### MCP Server (`server.py`)
Creates a `FastMCP` instance and registers tools/prompts/resources via a modular registry pattern:
- `donna/tools/__init__.py` → `register_all_tools(mcp)` calls each module's `register(mcp)`
- `donna/prompts/__init__.py` → `register_all_prompts(mcp)`
- `donna/resources/__init__.py` → `register_all_resources(mcp)`

### Voice Agent (`agent_donna.py`)
- Provider selection via constants at top of file: `STT_PROVIDER`, `LLM_PROVIDER`, `TTS_PROVIDER`
- `DonnaAgent` extends `livekit.agents.voice.Agent`, wires MCP server as tool source
- WSL host IP resolution logic exists but is currently bypassed (hardcoded to 127.0.0.1)

### Adding a New Tool
1. Create/edit a file in `donna/tools/`
2. Define a `register(mcp)` function with `@mcp.tool()` decorated functions
3. Import and call `register(mcp)` in `donna/tools/__init__.py`

## Environment

Requires `.env` file (copy from `.env.example`). Key variables:
- `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET` — LiveKit Cloud
- `GOOGLE_API_KEY` — Gemini LLM (default)
- `SARVAM_API_KEY` — Sarvam STT (default)
- `OPENAI_API_KEY` — OpenAI TTS (default)

## Tech Stack

- Python ≥ 3.11, managed with `uv`
- FastMCP for MCP server
- LiveKit Agents with plugins: google, openai, sarvam, silero, deepgram, groq
- `python-dotenv` for env loading, `httpx` for HTTP
