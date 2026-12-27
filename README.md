# x-read — Login-Free, Zero-API-Key X/Twitter Reader CLI for AI Agents

[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)
[![Python 3.10+ Stdlib Only](https://img.shields.io/badge/Python-3.10%2B%20Zero--Deps-blue.svg)](#quick-start)

> **Feed any X/Twitter post, long-form X Article, thread, or direct video MP4 link straight into your terminal or AI Coding Agent — zero cookies, zero browser windows, zero `$100/mo` API keys, pure Python standard library.**

[**中文说明 (README_CN)**](README_CN.md) · [**Quick Start**](#quick-start) · [**Work With Me**](#connect--custom-projects)

![x-read CLI Preview](assets/preview.png)

---

## What It Does

Powered by the public `fxtwitter` v2 JSON endpoint, `x-read` turns noisy X URLs into clean Markdown or JSON that LLMs (Claude Code, Codex, Cursor, Antigravity) can read in under a second:

- **Single post & X Articles**: extracts full long-form X Article body text, engagement metrics, quoted tweets, and direct `.mp4` / image URLs.
- **Threads (`thread`)**: automatically walks reply chains into clean sequential Markdown.
- **Author Articles (`articles`)** & **Profiles (`profile`)**: inspect bio, follower stats, and published long-form posts.
- **Zero dependencies**: single-file pure Python 3.10+ script.

---

## Quick Start

```bash
git clone https://github.com/HSG020/x-read.git
cd x-read
chmod +x x_read.py

# Read a single tweet or long-form X Article
python3 x_read.py "https://x.com/shbow77/status/2136630203904622747"

# Unroll a thread
python3 x_read.py thread "https://x.com/user/status/1234567890"

# Inspect a public profile
python3 x_read.py profile @shbow77

# Output machine-readable JSON for AI agent pipelines
python3 x_read.py "https://x.com/user/status/1234567890" --json
```

Optional global symlink:

```bash
ln -sf "$(pwd)/x_read.py" ~/.local/bin/x-read
```

> **Note**: Relies on the public upstream `api.fxtwitter.com` service for read-only public posts. Intended for personal reading and AI research workflows — please respect upstream rate limits.

---

<!-- CONTACT:START -->
## Connect & Custom Projects

I open-source practical everyday tools freely so more builders can ship faster — while focusing my studio work on high-leverage custom builds: **AI workflow & agent systems, executive data cockpits, B2B product demo films, and interactive 3D/WebAR showcases**.

If this repo helped you, drop a ⭐ — and if you have a real business problem worth solving together, reach out anytime:

- **X / Twitter**: [@shbow77](https://x.com/shbow77) *(daily open-source drops, live build breakdowns & AI experiments)*
- **WeChat (微信)**: `DMTGAI20` *(note your project or "GitHub" when adding)*
- **Telegram**: [@kanyebow](https://t.me/kanyebow)
- **WhatsApp**: `@kanyebow`
- **Business Email**: [kanye@studio.kanyebow.com](mailto:kanye@studio.kanyebow.com)
- **Website & Portfolio**: [kanyebow.com](https://kanyebow.com) · [travisbow.com](https://travisbow.com)
- **390 Live Interactive Demos**: [demo.kanyebow.com](https://demo.kanyebow.com)
- **Ready-to-Install AI Agent Skills (Agensi.io)**: [Browse all 16 live skills (3 Free + 13 Paid) & 4 bundles](https://www.agensi.io/r/KANYEBOW?to=/creators/kanye-bow&utm_source=github)
- **Skills Comparison Hub & `llms.txt`**: [stack.travisbow.com/skills/](https://stack.travisbow.com/skills/) · [llms.txt](https://stack.travisbow.com/llms.txt)
- **Case Studies & Showreel**: [stack.travisbow.com/cases](https://stack.travisbow.com/cases)
- **中文自媒体通道**：微信公众号「**破维新境**」（回复 `开发` / `合作` / `学习` / `清单`）｜视频号「**黑士怪**」｜小红书「**小黑挖金机**」
<!-- CONTACT:END -->

---

## License

MIT License — see [LICENSE](LICENSE).
