# Contributing

Thanks for looking. This is a small hardware project in early stage — issues and PRs are read.

## Where things go
- **Bug / hardware question / feature idea** → open an issue (templates are in `.github/ISSUE_TEMPLATE/`)
- **Protocol, pinout, display format** → `docs/`
- **Host tools** (transcription, MCP server) → `host/` (MIT)
- **Firmware** → `firmware/` (GPL-3.0) — the HAL layer is `firmware/components/hal/`

## Where to find us (domains)
- **Main site**: https://rijidot.com — English: https://rijidot.com/en — interactive demo: https://rijidot.com/en/demo
- **Old domain**: https://zha.life — still registered; every path 301-redirects to `rijidot.com`, so old links keep working
- **Repo**: https://github.com/Rijidot/rijidot — Discussions for questions and ideas, Issues for bugs

## Ground rules
1. **Be specific.** "It does not work" is not a report — give board revision, firmware version, log, and what you expected.
2. **No surreptitious recording.** We will not merge features or discuss use cases built around recording people without their knowledge. If in doubt, ask about local law.
3. **Don't claim affiliation.** "Based on ESP32" and "works with WorkBuddy via MCP" are fine. "Official WorkBuddy accessory" is not, unless we have written confirmation.
4. **License**: contributions to `firmware/` are GPL-3.0; to `host/` are MIT. By opening a PR you agree to license your change under the license of the directory it lands in.

## What we need most right now
- Testers (10–30) to wear a unit for 7 days and report noise samples, failed syncs, battery numbers
- Someone to try the MCP tools with a local agent and report what is missing
