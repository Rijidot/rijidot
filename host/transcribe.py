#!/usr/bin/env python3
"""
瑞吉豆 · 本地转写：一天的录音 → transcript.json（时间戳 + 文字）

用 whisper.cpp（whisper-cli）在**你自己电脑**上跑，不出网。

用法：
    python3 transcribe.py --day 20261210
    python3 transcribe.py --all                 # 所有天
    python3 transcribe.py --day 20261210 --model /path/ggml-large-v3-turbo-q5_0.bin

输出：~/rijidot-data/YYYYMMDD/transcript.json
    {"segments":[{"time":"09:12","text":"..."}], "source":"whisper.cpp"}

跳过：太短/太安静的片段（避免 whisper 在静音上编「谢谢观看」这类词）。
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import wave

DATA = os.path.expanduser("~/rijidot-data")
DEFAULT_MODEL = os.environ.get("RIJIDOT_WHISPER_MODEL") or os.path.expanduser("~/models/ggml-large-v3-turbo-q5_0.bin")

# whisper 在静音/噪声上常见的幻觉词（出现就丢）
JUNK = ("谢谢观看", "谢谢收看", "请不吝点赞", "字幕由", "Amara", "订阅", "谢谢大家", "字幕志愿者")


def rms_db(path: str) -> float:
    """粗略音量（dBFS），用来判静音"""
    import array
    import math
    try:
        with wave.open(path, "rb") as w:
            n = w.getnframes()
            raw = w.readframes(min(n, 16000 * 30))
            if not raw or w.getsampwidth() != 2:
                return -120.0
            a = array.array("h")
            a.frombytes(raw[: len(raw) // 2 * 2])
            if not a:
                return -120.0
            peak = max(max(a), -min(a))
            return 20 * math.log10(max(peak / 32768.0, 1e-9))
    except Exception:
        return -120.0


def transcribe_one(path: str, model: str, lang: str) -> list:
    """返回 [(offset_seconds, text), ...]"""
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, "o")
        cmd = ["whisper-cli", "-m", model, "-f", path, "-l", lang, "-oj", "-of", out, "-nt", "-np"]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1800)
        j = json.loads(open(out + ".json", encoding="utf-8", errors="replace").read())
        res = []
        for it in j.get("transcription", []):
            t = (it.get("text") or "").strip()
            if not t or any(k in t for k in JUNK):
                continue
            res.append((it.get("offsets", {}).get("from", 0) / 1000.0, t))
        return res


def hhmm(base: str, offset_s: float) -> str:
    """base='091238' + offset → '09:14'"""
    h, m, s = int(base[0:2]), int(base[2:4]), int(base[4:6])
    total = h * 3600 + m * 60 + s + int(offset_s)
    return f"{(total // 3600) % 24:02d}:{(total % 3600) // 60:02d}"


def do_day(day: str, model: str, lang: str, min_db: float = -45.0) -> int:
    d = os.path.join(DATA, day)
    if not os.path.isdir(d):
        print(f"{day}: 没有这个目录")
        return 1
    wavs = sorted(f for f in os.listdir(d) if f.lower().endswith(".wav"))
    segs = []
    skipped = 0
    for f in wavs:
        m = re.match(r"^(?:\d{8}_)?(\d{6})\.wav$", f)
        p = os.path.join(d, f)
        try:
            db = rms_db(p)
        except Exception:
            db = -120.0
        if db < min_db or os.path.getsize(p) < 2000:
            skipped += 1
            continue
        try:
            for off, text in transcribe_one(p, model, lang):
                segs.append({"time": hhmm(m.group(1) if m else "000000", off), "text": text, "file": f})
        except Exception as e:
            print(f"  [warn] {f}: {e}", file=sys.stderr)
    segs.sort(key=lambda s: s["time"])
    out = os.path.join(d, "transcript.json")
    json.dump({"segments": segs, "source": "whisper.cpp"}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{day}: {len(wavs)} 个 wav，转写 {len(segs)} 段（跳过静音 {skipped} 个）→ {out}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--day")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--lang", default="zh")
    ap.add_argument("--min-db", type=float, default=-45.0)
    a = ap.parse_args()
    if not os.path.exists(a.model):
        print(f"找不到 whisper 模型：{a.model}", file=sys.stderr)
        return 2
    days = sorted(x for x in os.listdir(DATA) if re.fullmatch(r"\d{8}", x)) if a.all else ([a.day] if a.day else [])
    if not days:
        ap.print_help()
        return 0
    for day in days:
        do_day(day, a.model, a.lang, a.min_db)
    return 0


if __name__ == "__main__":
    sys.exit(main())
