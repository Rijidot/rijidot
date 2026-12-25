# host/ — host-side tools (MIT)

Runs on **your** machine. Nothing here talks to a vendor cloud.

| file | what it does |
|---|---|
| `mcp_server.py` | stdio MCP server: `rijidot_search` · `rijidot_day` · `rijidot_todos` · `rijidot_screen` |
| `transcribe.py` | local transcription with whisper.cpp → `~/rijidot-data/YYYYMMDD/transcript.json` |

Data layout: `~/rijidot-data/YYYYMMDD/` — audio (wav), photos (jpg), `transcript.json`, optional summary.

## Run

```bash
python3 host/mcp_server.py          # MCP over stdio
python3 host/transcribe.py --day 20261210
```

Client config:

```json
{"mcpServers": {"rijidot": {"command": "python3", "args": ["/abs/path/host/mcp_server.py"]}}}
```
