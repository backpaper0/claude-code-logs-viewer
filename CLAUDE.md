# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

- **Run the application**: `uv run task main` or `streamlit run app.py --server.address 0.0.0.0 --server.port 8502`
- **Type checking**: `uv run ty check`
- **Linting and formatting**: `ruff check` and `ruff format`
- **Install dependencies**: `uv sync`

## Architecture Overview

This is a Streamlit-based web application for viewing Claude Code session logs. The application follows a modular architecture with clear separation of concerns:

### Core Components

- **`app.py`**: Main Streamlit application entry point. Contains the UI rendering logic including message display, tool visualization, and session navigation. Uses a pattern-matching approach for rendering different message and tool types.

- **`sessions.py`**: Session management layer. `SessionManager` handles discovery and loading of session files from the projects directory structure. `SessionInfo` represents individual sessions with metadata like project name, session ID, and update time.

- **`messages.py`**: Message parsing and data modeling. `MessageManager` loads and parses JSONL log files. Contains typed models for different message types (Assistant, User, System, Summary) and tool results with proper content extraction.

- **`settings.py`**: Configuration management using Pydantic Settings. Defines the projects directory path (defaults to `~/.claude/projects`).

### Data Flow

1. `SessionManager` scans the projects directory for `*.jsonl` files
2. Each JSONL file represents a Claude Code session with one JSON object per line
3. `MessageManager` parses the JSONL format into typed Python objects
4. Streamlit UI renders messages with specialized rendering for different tool types

### Tool Rendering

The application provides custom visualization for Claude Code tools including Bash commands, file operations (Edit, MultiEdit, Read, Write), search tools (Glob, Grep), and task management (TodoWrite). Tool results are displayed in expandable sections with syntax highlighting.

### Session Organization

Sessions are organized by project name (derived from parent directory) and displayed in the sidebar with timestamps. The application supports URL-based session navigation via query parameters.