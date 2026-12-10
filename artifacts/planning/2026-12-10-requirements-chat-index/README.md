# Prosiform requirements chat index

Intake source for a workflow that extracts Prosiform requirements from the agent chats in which its work was specified. [chats.jsonl](chats.jsonl) lists one chat per line, oldest first.

## Scope

- **Included** — Claude Code and Codex chats led by a person, in which Prosiform work was specified, planned, delivered or reviewed.
- **Excluded** — chats started by a script (eval trials, bundle runs, subagents, `codex exec`, `claude -p`), chats about other products, and housekeeping (usage checks, branch cleanup with no policy decided).
- **Assigned by content** — a chat belongs here for what it discusses, whatever folder it ran in.

## Record

| Field | Meaning |
|---|---|
| `tool` | `claude-code` or `codex` |
| `session_id` | The harness's session id |
| `started` | Date of the first human prompt |
| `title` | Short neutral title |
| `role` | `primary`: the chat is about Prosiform. `secondary`: the chat is about a workflow built with Prosiform and sets Prosiform requirements along the way |
| `human_turns` | Count of human prompts in the chat |

## Locating a transcript

On the machine that ran the chat:

- `claude-code` — `~/.claude/projects/*/<session_id>.jsonl`
- `codex` — `~/.codex/sessions/YYYY/MM/DD/rollout-*-<session_id>.jsonl`

## Coverage

- Codex history runs from 2026-09-22. Claude Code history kept on this machine runs from 2026-11-08; earlier Claude Code chats were not retained.
- Chats from a workflow-server workspace are included where they specify Prosiform work.
