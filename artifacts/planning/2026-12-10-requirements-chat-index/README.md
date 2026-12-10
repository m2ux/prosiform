# Prosiform requirements chat index

Intake source for a workflow that extracts Prosiform requirements from the agent chats in which its work was specified. [chats.jsonl](chats.jsonl) lists one chat per line, oldest first.

## Scope

- **Included** — Claude Code, Codex and Cursor agent chats led by a person, in which Prosiform work was specified, planned, delivered or reviewed.
- **Excluded** — chats started by a script (eval trials, bundle runs, subagents and dispatched delivery sessions, `codex exec`, `claude -p`, `cursor-agent`), chats about other products, and housekeeping (usage checks, branch cleanup with no policy decided).
- **Assigned by content** — a chat belongs here for what it discusses, whatever folder it ran in.

## Record

| Field | Meaning |
|---|---|
| `tool` | `claude-code`, `codex` or `cursor` |
| `session_id` | The harness's session id; for `cursor`, the composer id |
| `started` | Date of the first human prompt |
| `title` | Short neutral title |
| `role` | `primary`: the chat is about Prosiform. `secondary`: the chat is about a workflow built with Prosiform and sets Prosiform requirements along the way |
| `human_turns` | Count of human prompts in the chat |

## Locating a transcript

On the machine that ran the chat:

- `claude-code` — `~/.claude/projects/*/<session_id>.jsonl`
- `codex` — `~/.codex/sessions/YYYY/MM/DD/rollout-*-<session_id>.jsonl`
- `cursor` — `~/.cursor/projects/*/agent-transcripts/<session_id>/<session_id>.jsonl`, human prompts inside `<user_query>`. A chat with no transcript lives in Cursor's `globalStorage/state.vscdb` table `cursorDiskKV`: `composerData:<session_id>` lists its messages as `bubbleId:<session_id>:<bubble>` rows (type 1 is human), or, in later chats, its base64 `conversationState` names `agentKv:blob:<sha256>` rows holding each message as JSON.

## Coverage

- Codex history runs from 2026-09-22. Claude Code history kept on this machine runs from 2026-11-08; earlier Claude Code chats were not retained. Cursor history runs from 2026-04-23; Prosiform work in Cursor starts on 2026-10-23.
- Chats from a workflow-server workspace are included where they specify Prosiform work.
