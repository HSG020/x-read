# x-read · 免登录、0 API Key 的 X (Twitter) 极速阅读命令行工具

> 专为终端用户和 AI Agent（Claude Code / Codex / Cursor / Antigravity）打造的单文件纯 Python 工具：免登账号、不开浏览器、不要付费 X API，一行命令秒读公开推文、万字 X Article 长文、串文和视频直链。

[**English README**](README.md) · [**联系与定制合作**](#联系我与定制合作)

![x-read 命令行预览](assets/preview.png)

## 快速使用

```bash
git clone https://github.com/HSG020/x-read.git
cd x-read

# 读单条推文或万字长文 Article
python3 x_read.py "https://x.com/shbow77/status/2136630203904622747"

# 展开整条串文
python3 x_read.py thread "https://x.com/user/status/1234567890"

# 查看公开主页资料
python3 x_read.py profile @shbow77

# 输出 JSON 供脚本或 AI Agent 解析
python3 x_read.py "https://x.com/user/status/1234567890" --json
```

---

<!-- CONTACT_CN:START -->
## 联系我与定制合作

日常顺手、通用、能帮到大家的小工具我会持续免费开源；如果你有更复杂、高价值的商业项目需要落地，欢迎直接找我聊：

- **专注方向**：企业 AI 工作流与多智能体落地 · 数据清洗与决策驾驶舱定制 · 商业产品演示片与 3D/WebAR 视觉交付
- **微信直连（WeChat）**：`DMTGAI20`（加好友备注来意或「开源」）
- **Telegram**：[@kanyebow](https://t.me/kanyebow)
- **WhatsApp**：`@kanyebow`
- **X / Twitter**：[@shbow77](https://x.com/shbow77)
- **商务合作邮箱**：[kanye@studio.kanyebow.com](mailto:kanye@studio.kanyebow.com)
- **个人官网 & 390 个在线体验站**：[kanyebow.com](https://kanyebow.com) · [travisbow.com](https://travisbow.com) · [demo.kanyebow.com](https://demo.kanyebow.com)
- **AI 技能商店与全量对比目录**：[Agensi 16 套技能（含 3 免费）与 4 套组合包](https://www.agensi.io/r/KANYEBOW?to=/creators/kanye-bow&utm_source=github_cn) · [技能对比页](https://stack.travisbow.com/skills/)
- **作品与案例展厅**：[stack.travisbow.com/cases](https://stack.travisbow.com/cases)
- **中文自媒体入口**：微信公众号「**破维新境**」（回复 `开发` / `合作` / `学习` / `清单`）｜视频号「**黑士怪**」｜小红书「**小黑挖金机**」
<!-- CONTACT_CN:END -->
