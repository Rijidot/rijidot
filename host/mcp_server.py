#!/usr/bin/env python3
"""
瑞吉豆 · MCP server（stdio）—— 让你的 agent 读你的一天

给 WorkBuddy / Claude / 任意 MCP 客户端用。本地 stdio，数据不出这台电脑。

工具：
  rijidot_search   在转写里搜（可选天数范围）
  rijidot_day      某一天的时间线（照片 + 录音 + 转写 + 总结）
  rijidot_todos    待办列表
  rijidot_screen   把一句话推到胸前那块屏（设备离线时返回 ok=false）

数据目录：~/rijidot-data/YYYYMMDD/
  *.jpg / *.wav            抓拍与录音（文件名含时间 HHMMSS）
  transcript.json          可选，{"segments":[{"time":"09:12","text":"..."}]}
  summary.md               可选，当天的日记/总结

用法：在 MCP 客户端里配 command=python3, args=[这个文件的绝对路径]
"""
import json
import os
import re
import sys
import time

DATA = os.path.expanduser("~/rijidot-data")
HOST_DIR = os.path.dirname(os.path.abspath(__file__))
VERSION = "0.1.0"


# ---------- 数据层 ----------
def _days(limit: int = 30) -> list:
    if not os.path.isdir(DATA):
        return []
    ds = [d for d in os.listdir(DATA) if re.fullmatch(r"\d{8}", d) and os.path.isdir(os.path.join(DATA, d))]
    return sorted(ds, reverse=True)[:limit]


def _load_transcript(day: str) -> list:
    p = os.path.join(DATA, day, "transcript.json")
    if not os.path.exists(p):
        return []
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception:
        return []
    segs = d.get("segments", d) if isinstance(d, dict) else d
    out = []
    for s in segs if isinstance(segs, list) else []:
        if isinstance(s, dict):
            out.append({"time": str(s.get("time", "")), "text": str(s.get("text", ""))})
        elif isinstance(s, str):
            out.append({"time": "", "text": s})
    return out


def _media(day: str) -> dict:
    d = os.path.join(DATA, day)
    res = {"photos": [], "audio": []}
    if not os.path.isdir(d):
        return res
    for f in sorted(os.listdir(d)):
        m = re.match(r"^(?:\d{8}_)?(\d{2})(\d{2})(\d{2})\.(jpg|jpeg|png|wav|m4a|opus|mp3)$", f, re.I)
        t = f"{m.group(1)}:{m.group(2)}" if m else ""
        item = {"time": t, "file": os.path.join(d, f)}
        if f.lower().endswith((".jpg", ".jpeg", ".png")):
            res["photos"].append(item)
        else:
            res["audio"].append(item)
    return res


def tool_search(q: str, days: int = 7) -> str:
    q = (q or "").strip().lower()
    if not q:
        return "需要 query"
    hits = []
    for day in _days(max(1, int(days))):
        for seg in _load_transcript(day):
            if q in seg["text"].lower():
                hits.append({"date": day, "time": seg["time"], "text": seg["text"]})
    if not hits:
        return f"最近 {days} 天没有包含「{q}」的转写（也可能这天还没转写）"
    lines = [f"{h['date']} {h['time']}  {h['text']}" for h in hits[:20]]
    return "\n".join(lines) + (f"\n…共 {len(hits)} 条" if len(hits) > 20 else "")


def tool_day(date: str = "") -> str:
    if not date:
        ds = _days(1)
        if not ds:
            return "没有数据"
        date = ds[0]
    if not os.path.isdir(os.path.join(DATA, date)):
        return f"没有 {date} 的记录"
    med = _media(date)
    tr = _load_transcript(date)
    out = [f"{date}：{len(med['photos'])} 张照片，{len(med['audio'])} 段录音，{len(tr)} 段转写"]
    for seg in tr[:30]:
        out.append(f"  {seg['time']} {seg['text']}")
    sp = os.path.join(DATA, date, "summary.md")
    if os.path.exists(sp):
        out.append("— 当天总结 —")
        out.append(open(sp, encoding="utf-8").read().strip()[:800])
    return "\n".join(out)


def tool_todos() -> str:
    p = os.path.join(DATA, "todos.json")
    if not os.path.exists(p):
        return "没有 todos.json"
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        return f"读不了 todos.json: {e}"
    items = d.get("items", d) if isinstance(d, dict) else d
    out = []
    for it in items if isinstance(items, list) else []:
        if isinstance(it, dict):
            out.append(("[x] " if it.get("done") else "[ ] ") + str(it.get("text", "")))
        else:
            out.append("[ ] " + str(it))
    return "\n".join(out) if out else "没有待办"


def tool_screen(text: str = "") -> str:
    if not text:
        return "需要 text"
    try:
        sys.path.insert(0, HOST_DIR)
        import pages
        from weather import dev_push, pack_codes, WHITE
        conf = json.load(open(os.path.join(DATA, "ha.json"), encoding="utf-8"))
        ip = conf.get("device")
        if not ip:
            return "ha.json 里没有 device"
        codes = pages.page_text(text[:24], "")
        blob = pack_codes(bytearray(WHITE if c == 255 else c for c in codes))
        dev_push(ip, blob)
        return f"已推到屏：{text}"
    except Exception as e:
        return f"推屏失败（设备离线？）：{e}"


TOOLS = [
    {
        "name": "rijidot_search",
        "description": "在瑞吉豆（Rijidot）的本地转写里搜索关键词，返回匹配的时间与文字。数据在用户自己的电脑上。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "关键词，如 客户 / 报价 / 钥匙"},
                "days": {"type": "integer", "description": "往回查几天，默认 7"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "rijidot_day",
        "description": "某一天的时间线：照片数、录音数、转写片段、当天总结。",
        "inputSchema": {
            "type": "object",
            "properties": {"date": {"type": "string", "description": "YYYYMMDD，省略=最近一天"}},
        },
    },
    {
        "name": "rijidot_todos",
        "description": "读出待办列表（todos.json）。",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "rijidot_screen",
        "description": "把一句话推到瑞吉豆胸前的六色墨水屏上（设备离线会失败）。",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string", "description": "要显示的一行字（≤24 字）"}},
            "required": ["text"],
        },
    },
]


def call_tool(name: str, args: dict) -> str:
    if name == "rijidot_search":
        return tool_search(args.get("query", ""), int(args.get("days", 7)))
    if name == "rijidot_day":
        return tool_day(args.get("date", ""))
    if name == "rijidot_todos":
        return tool_todos()
    if name == "rijidot_screen":
        return tool_screen(args.get("text", ""))
    return f"未知工具：{name}"


# ---------- MCP stdio ----------
def reply(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle(msg: dict):
    mid = msg.get("id")
    method = msg.get("method", "")
    if method == "initialize":
        return reply({"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "rijidot", "version": VERSION},
        }})
    if method in ("notifications/initialized", "initialized"):
        return None
    if method == "tools/list":
        return reply({"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}})
    if method == "tools/call":
        p = msg.get("params", {}) or {}
        try:
            text = call_tool(p.get("name", ""), p.get("arguments", {}) or {})
        except Exception as e:
            text = f"出错：{e}"
        return reply({"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": text}]}})
    if method == "ping":
        return reply({"jsonrpc": "2.0", "id": mid, "result": {}})
    if mid is not None:
        return reply({"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"unknown method {method}"}})


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except Exception:
            continue
        handle(msg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
