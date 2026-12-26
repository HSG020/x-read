#!/usr/bin/env python3
"""x-read: Login-free X/Twitter reader powered by fxtwitter v2 API."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

API_BASE = "https://api.fxtwitter.com"
USER_AGENT = "XReadCLI/1.0"
TIMEOUT_SEC = 15

STATUS_ID_RE = re.compile(r"(?:status|statuses)/(\d+)")
HANDLE_URL_RE = re.compile(r"https?://(?:www\.)?(?:x\.com|twitter\.com)/([A-Za-z0-9_]{1,30})")


def parse_status_id(raw: str) -> str:
    raw = raw.strip()
    if raw.isdigit():
        return raw
    m = STATUS_ID_RE.search(raw)
    if m:
        return m.group(1)
    raise ValueError(f"无法从输入提取推文 ID: {raw}")


def parse_handle(raw: str) -> str:
    raw = raw.strip()
    m = HANDLE_URL_RE.match(raw)
    if m:
        return m.group(1)
    handle = raw.lstrip("@").split("/")[0].split("?")[0]
    if not handle or not re.match(r"^[A-Za-z0-9_]{1,30}$", handle):
        raise ValueError(f"无效的 X 用户名: {raw}")
    return handle


def api_get(path: str, params: dict[str, str] | None = None) -> tuple[int, Any]:
    url = f"{API_BASE}{path}"
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SEC) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(body)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(body)
        except Exception:
            parsed = {"raw": body[:300]}
        return e.code, parsed


def extract_article_text(article: dict[str, Any] | None) -> tuple[str, str]:
    if not isinstance(article, dict):
        return "", ""
    title = str(article.get("title") or "").strip()
    chunks: list[str] = []
    content = article.get("content")
    if isinstance(content, dict):
        blocks = content.get("blocks")
        if isinstance(blocks, list):
            for b in blocks:
                if isinstance(b, dict):
                    t = str(b.get("text") or "").strip()
                    if t:
                        chunks.append(t)
    elif isinstance(content, str) and content.strip():
        chunks.append(content.strip())
    if not chunks:
        for key in ("plain_text", "text", "preview_text"):
            val = article.get(key)
            if isinstance(val, str) and val.strip():
                chunks.append(val.strip())
                break
    return title, "\n\n".join(chunks)


def format_media(media: dict[str, Any] | None) -> list[str]:
    if not isinstance(media, dict):
        return []
    lines: list[str] = []
    for p in media.get("photos") or []:
        if isinstance(p, dict) and p.get("url"):
            lines.append(f"  - [图] {p['url']} ({p.get('width')}x{p.get('height')})")
    for v in media.get("videos") or []:
        if not isinstance(v, dict):
            continue
        dur = v.get("duration")
        dur_str = f"{dur:.1f}s" if isinstance(dur, (int, float)) else "?"
        lines.append(f"  - [视频 {dur_str}] 主链: {v.get('url', '')}")
        mp4s = [
            f for f in (v.get("formats") or v.get("variants") or [])
            if isinstance(f, dict) and str(f.get("url", "")).split("?")[0].endswith(".mp4")
        ]
        if mp4s:
            mp4s.sort(key=lambda x: x.get("bitrate") or 0)
            low = mp4s[0]
            if low.get("url") and low.get("url") != v.get("url"):
                lines.append(f"    低码率 MP4: {low['url']}")
    return lines


def format_status(st: dict[str, Any], header_prefix: str = "") -> str:
    author = st.get("author") or {}
    name = author.get("name") or ""
    handle = author.get("screen_name") or ""
    created = st.get("created_at") or ""
    url = st.get("url") or ""
    reposts = st.get("reposts") if st.get("reposts") is not None else st.get("retweets", "-")
    stats = (
        f"浏览 {st.get('views', '-')} | 赞 {st.get('likes', '-')} | "
        f"转 {reposts} | 评 {st.get('replies', '-')} | 藏 {st.get('bookmarks', '-')}"
    )
    out = [
        f"{header_prefix}{name} (@{handle}) · {created}",
        f"URL: {url}",
        f"数据: {stats}",
        "",
        str(st.get("text") or "").strip(),
    ]
    art_title, art_body = extract_article_text(st.get("article"))
    if art_title or art_body:
        out.append("")
        out.append(f"=== X Article: {art_title} ===")
        out.append(art_body)
    media_lines = format_media(st.get("media"))
    if media_lines:
        out.append("")
        out.append("媒体:")
        out.extend(media_lines)
    quote = st.get("quote")
    if isinstance(quote, dict):
        out.append("")
        out.append("--- 引用推文 ---")
        out.append(format_status(quote))
    return "\n".join(out)


def cmd_status(target: str, as_json: bool) -> int:
    sid = parse_status_id(target)
    code, data = api_get(f"/2/status/{sid}")
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0 if code == 200 else 1
    if code != 200 or not isinstance(data, dict) or not data.get("status"):
        print(f"获取失败 (HTTP {code}): {data}", file=sys.stderr)
        return 1
    print(format_status(data["status"]))
    return 0


def cmd_thread(target: str, as_json: bool) -> int:
    sid = parse_status_id(target)
    code, data = api_get(f"/2/thread/{sid}")
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0 if code == 200 else 1
    if code != 200 or not isinstance(data, dict):
        print(f"获取串文失败 (HTTP {code}): {data}", file=sys.stderr)
        return 1
    items = data.get("thread") or ([data["status"]] if data.get("status") else [])
    if not items:
        print("未返回串文条目。", file=sys.stderr)
        return 1
    print(f"共 {len(items)} 条串文:\n")
    for idx, item in enumerate(items, 1):
        print(f"================ #{idx} ================")
        print(format_status(item))
        print()
    return 0


def cmd_profile(target: str, as_json: bool) -> int:
    handle = parse_handle(target)
    code, data = api_get(f"/2/profile/{handle}")
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0 if code == 200 else 1
    if code != 200 or not isinstance(data, dict) or not data.get("user"):
        print(f"获取主页失败 (HTTP {code}): {data}", file=sys.stderr)
        return 1
    u = data["user"]
    print(f"{u.get('name')} (@{u.get('screen_name')}) | ID: {u.get('id')}")
    print(f"粉丝: {u.get('followers')} | 关注: {u.get('following')} | 推文数: {u.get('tweets')} | 加入: {u.get('joined')}")
    if u.get("website"):
        w = u["website"]
        print(f"网站: {w.get('url') if isinstance(w, dict) else w}")
    print(f"简介:\n{u.get('description', '')}")
    return 0


def slugify_filename(text: str, max_len: int = 64) -> str:
    cleaned = re.sub(r"[^\w\u4e00-\u9fff\- ]+", "", text).strip()
    cleaned = re.sub(r"\s+", "-", cleaned)
    return (cleaned[:max_len].strip("-") or "untitled")


def export_articles(handle: str, items: list[dict[str, Any]], out_dir: Path, limit: int | None) -> int:
    if limit and limit > 0:
        items = items[:limit]
    out_dir.mkdir(parents=True, exist_ok=True)
    enriched: list[dict[str, Any]] = []

    for idx, item in enumerate(items, 1):
        sid = str(item.get("id") or "")
        title, body = extract_article_text(item.get("article"))
        full_item = item
        # Fetch full status when article content blocks are truncated/missing
        art_obj = item.get("article")
        has_blocks = isinstance(art_obj, dict) and isinstance(art_obj.get("content"), dict) and bool(art_obj["content"].get("blocks"))
        if sid and (not has_blocks or len(body) < 400):
            code, detail = api_get(f"/2/status/{sid}")
            if code == 200 and isinstance(detail, dict) and isinstance(detail.get("status"), dict):
                full_item = detail["status"]
                t2, b2 = extract_article_text(full_item.get("article"))
                if len(b2) > len(body):
                    title, body = t2 or title, b2
            time.sleep(0.25)

        views = int(full_item.get("views") or 0)
        likes = int(full_item.get("likes") or 0)
        reposts = int(
            full_item.get("reposts")
            if full_item.get("reposts") is not None
            else (full_item.get("retweets") or 0)
        )
        replies = int(full_item.get("replies") or 0)
        bookmarks = int(full_item.get("bookmarks") or 0)
        bm_rate = (bookmarks / views * 100.0) if views > 0 else 0.0
        created = str(full_item.get("created_at") or "")
        url = str(full_item.get("url") or "")
        display_title = title or (str(full_item.get("text") or "").strip().splitlines()[0][:80] if full_item.get("text") else sid)
        fname = f"{idx:02d}_{sid}_{slugify_filename(display_title)}.md"
        fpath = out_dir / fname

        md_lines = [
            "---",
            f'title: "{display_title.replace(chr(34), chr(39))}"',
            f"author: @{handle}",
            f"id: \"{sid}\"",
            f"url: {url}",
            f"created_at: \"{created}\"",
            f"views: {views}",
            f"likes: {likes}",
            f"reposts: {reposts}",
            f"replies: {replies}",
            f"bookmarks: {bookmarks}",
            f"bookmark_rate_pct: {bm_rate:.2f}",
            f"chars: {len(body)}",
            "---",
            "",
            f"# {display_title}",
            "",
            f"> 原文：{url} ｜ 发布：{created} ｜ 浏览：{views:,} ｜ 赞：{likes:,} ｜ 转：{reposts:,} ｜ 评：{replies:,} ｜ 藏：{bookmarks:,}（收藏率 **{bm_rate:.2f}%**）",
            "",
            body or str(full_item.get("text") or "").strip(),
            "",
        ]
        fpath.write_text("\n".join(md_lines), encoding="utf-8")
        enriched.append({
            "rank_src": idx,
            "id": sid,
            "title": display_title,
            "file": fname,
            "url": url,
            "created_at": created,
            "views": views,
            "likes": likes,
            "reposts": reposts,
            "replies": replies,
            "bookmarks": bookmarks,
            "bookmark_rate_pct": round(bm_rate, 2),
            "chars": len(body),
        })

    # Write sorted INDEX.md by bookmarks descending
    ranked = sorted(enriched, key=lambda x: (x["bookmarks"], x["views"]), reverse=True)
    index_lines = [
        f"# @{handle} X Articles 对标长文库（共 {len(enriched)} 篇，按收藏数排序）",
        "",
        "| 排名 | 标题 | 收藏 | 浏览 | 收藏率 | 赞 | 转 | 字数 | 本地全文 | 原文 |",
        "| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |",
    ]
    for r_i, row in enumerate(ranked, 1):
        safe_t = row["title"].replace("|", "\\|")
        index_lines.append(
            f"| {r_i} | {safe_t} | **{row['bookmarks']:,}** | {row['views']:,} | {row['bookmark_rate_pct']:.2f}% | "
            f"{row['likes']:,} | {row['reposts']:,} | {row['chars']:,} | [{row['file']}](./{row['file']}) | [原帖]({row['url']}) |"
        )
    (out_dir / "INDEX.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8")
    (out_dir / "articles_meta.json").write_text(json.dumps(ranked, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"已导出 @{handle} 的 {len(enriched)} 篇 X Articles 到: {out_dir}")
    print(f"爆款榜单: {out_dir / 'INDEX.md'}")
    print("\nTop 5（按收藏数）:")
    for r_i, row in enumerate(ranked[:5], 1):
        print(f"  {r_i}. [{row['bookmarks']:,} 藏 / {row['views']:,} 览 / 收藏率 {row['bookmark_rate_pct']:.2f}% / {row['chars']:,} 字] {row['title']}")
    return 0


def cmd_paginated_list(
    handle: str,
    endpoint: str,
    pages: int,
    as_json: bool,
    export_dir: str | None = None,
    limit: int | None = None,
) -> int:
    all_items: list[dict[str, Any]] = []
    cursor: str | None = None
    last_code = 200
    last_payload: Any = None
    for _ in range(max(1, pages)):
        params = {"cursor": cursor} if cursor else None
        code, data = api_get(f"/2/profile/{handle}/{endpoint}", params=params)
        last_code, last_payload = code, data
        if code != 200 or not isinstance(data, dict):
            break
        batch = data.get("results") or []
        all_items.extend(batch)
        next_cur = (data.get("cursor") or {}).get("bottom")
        if not batch or not next_cur or next_cur == cursor:
            break
        cursor = next_cur

    if export_dir and endpoint == "articles":
        if not all_items:
            print(f"未拉取到 @{handle} 的任何 X Articles (HTTP {last_code})", file=sys.stderr)
            return 1
        return export_articles(handle, all_items, Path(export_dir).expanduser(), limit)

    if as_json:
        print(json.dumps({"code": last_code, "count": len(all_items), "results": all_items, "last_cursor": cursor}, ensure_ascii=False, indent=2))
        return 0 if all_items or last_code == 200 else 1

    if not all_items and last_code != 200:
        hint = ""
        if endpoint == "statuses":
            hint = "（提示：fxtwitter 的 /statuses 接口受上游池波动影响经常返回 404/500，可改用 articles / 单帖直读或其他采集方案）"
        print(f"拉取 @{handle}/{endpoint} 失败 (HTTP {last_code}){hint}: {last_payload}", file=sys.stderr)
        return 1

    print(f"@{handle} 的 {endpoint}（共 {len(all_items)} 条）:\n")
    for idx, item in enumerate(all_items, 1):
        art = item.get("article")
        title = (art.get("title") if isinstance(art, dict) else "") or ""
        first_line = str(item.get("text") or "").strip().splitlines()[0] if item.get("text") else ""
        label = title or first_line[:90]
        print(f"{idx:02d}. [{item.get('created_at', '')}] {label}")
        print(f"    URL: {item.get('url', '')} | 浏览 {item.get('views', '-')} | 赞 {item.get('likes', '-')} | 藏 {item.get('bookmarks', '-')}")
    return 0


def cmd_trends(as_json: bool) -> int:
    code, data = api_get("/2/trends")
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0 if code == 200 else 1
    if code != 200 or not isinstance(data, dict):
        print(f"获取热搜失败 (HTTP {code}): {data}", file=sys.stderr)
        return 1
    trends = data.get("trends") or []
    print(f"X 当前热搜（共 {len(trends)} 条）:\n")
    for idx, tr in enumerate(trends, 1):
        name = tr.get("name") or tr.get("title") or str(tr)
        ctx = tr.get("context") or tr.get("category") or ""
        print(f"{idx:02d}. {name}" + (f" ({ctx})" if ctx else ""))
    return 0


def main() -> int:
    argv = sys.argv[1:]
    subcommands = {"status", "thread", "articles", "profile", "statuses", "trends"}
    # Shorthand: `x-read <url_or_id>` defaults to `status`
    if argv and argv[0] not in subcommands and not argv[0].startswith("-"):
        argv = ["status"] + argv

    parser = argparse.ArgumentParser(
        prog="x-read",
        description="免登录 X/Twitter 公开内容秒读工具（基于 fxtwitter v2 API，自定义 UA，不触碰主力号 Cookie）",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_st = sub.add_parser("status", help="读取单条推文 / 万字 X Article / 媒体直链（默认子命令）")
    p_st.add_argument("target", help="X 推文 URL 或纯数字 ID")
    p_st.add_argument("--json", action="store_true", help="输出原始 JSON")

    p_th = sub.add_parser("thread", help="展开整条 Thread 串文")
    p_th.add_argument("target", help="X 推文 URL 或纯数字 ID")
    p_th.add_argument("--json", action="store_true", help="输出原始 JSON")

    p_ar = sub.add_parser("articles", help="拉取并可选导出博主发布的全部 X Articles 长文")
    p_ar.add_argument("handle", help="@用户名 或主页 URL")
    p_ar.add_argument("--pages", type=int, default=1, help="分页拉取页数（默认 1）")
    p_ar.add_argument("--limit", type=int, default=None, help="导出篇数上限（默认全部）")
    p_ar.add_argument("--export", dest="export_dir", default=None, help="导出全部正文 Markdown + 爆款 INDEX.md 到指定目录")
    p_ar.add_argument("--json", action="store_true", help="输出 JSON")

    p_pr = sub.add_parser("profile", help="获取博主主页资料与粉丝数")
    p_pr.add_argument("handle", help="@用户名 或主页 URL")
    p_pr.add_argument("--json", action="store_true", help="输出原始 JSON")

    p_su = sub.add_parser("statuses", help="尝试拉取博主推文时间线（上游易 404/500，仅供参考）")
    p_su.add_argument("handle", help="@用户名 或主页 URL")
    p_su.add_argument("--pages", type=int, default=1, help="分页拉取页数（默认 1）")
    p_su.add_argument("--json", action="store_true", help="输出 JSON")

    p_tr = sub.add_parser("trends", help="拉取 X 当前热搜趋势")
    p_tr.add_argument("--json", action="store_true", help="输出原始 JSON")

    args = parser.parse_args(argv)
    try:
        if args.cmd == "status":
            return cmd_status(args.target, args.json)
        if args.cmd == "thread":
            return cmd_thread(args.target, args.json)
        if args.cmd == "articles":
            return cmd_paginated_list(
                parse_handle(args.handle),
                "articles",
                args.pages,
                args.json,
                export_dir=args.export_dir,
                limit=args.limit,
            )
        if args.cmd == "profile":
            return cmd_profile(args.handle, args.json)
        if args.cmd == "statuses":
            return cmd_paginated_list(parse_handle(args.handle), "statuses", args.pages, args.json)
        if args.cmd == "trends":
            return cmd_trends(args.json)
    except ValueError as e:
        print(f"参数错误: {e}", file=sys.stderr)
        return 2
    except Exception as e:
        print(f"请求异常: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
