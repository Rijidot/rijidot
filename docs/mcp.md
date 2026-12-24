# MCP tools

The host runs a stdio MCP server (`host/mcp_server.py`). Data never leaves the machine it
runs on — unless you point a tool at a cloud service yourself.

| Tool | Input | Returns |
|---|---|---|
| `rijidot_search` | `query`, `days?` | matching transcript segments with date/time |
| `rijidot_day` | `date?` (YYYYMMDD) | timeline: photos, audio, transcript, summary |
| `rijidot_todos` | — | current to-do list |
| `rijidot_screen` | `text`, `sub?` | pushes a line to the e-paper screen |

## Client config example

```json
{
  "mcpServers": {
    "rijidot": {
      "command": "python3",
      "args": ["/path/to/host/mcp_server.py"]
    }
  }
}
```
