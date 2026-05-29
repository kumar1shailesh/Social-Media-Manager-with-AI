from __future__ import annotations

from smm_ai.models import Post, Trend


def to_markdown(payload) -> str:
    if isinstance(payload, dict) and "trends" in payload and "posts" in payload:
        return _full_run_md(payload)
    if isinstance(payload, list) and payload and isinstance(payload[0], Trend):
        return _trends_md(payload)
    if isinstance(payload, list) and payload and isinstance(payload[0], Post):
        return _posts_md(payload)
    return "_no renderable payload_"


def _trends_md(trends: list[Trend]) -> str:
    lines = ["# Trending right now", ""]
    for t in trends:
        lines.append(f"- **{t.title}** (score {t.score:.2f}) — `{t.source}` "
                     f"[{', '.join(t.keywords) or '—'}]")
    return "\n".join(lines)


def _posts_md(posts: list[Post]) -> str:
    lines = [f"# Drafted posts ({len(posts)})", ""]
    for p in posts:
        lines.append(f"## {p.platform.upper()} — {p.post_id}")
        lines.append(f"- status: `{p.status.value}` | chars: {p.char_count()} | trend: `{p.trend_id}`")
        if p.audio_track_id:
            lines.append(f"- audio: `{p.audio_track_id}`")
        if p.moderation_notes:
            lines.append("- moderation: " + ", ".join(p.moderation_notes))
        lines.append("")
        lines.append("> " + p.body.replace("\n", "\n> "))
        if p.hashtags:
            lines.append("")
            lines.append("Hashtags: " + " ".join(p.hashtags))
        lines.append("")
    return "\n".join(lines)


def _full_run_md(payload: dict) -> str:
    out: list[str] = []
    out.append("# Auto-run report")
    out.append("")
    out.append(f"dry_run: **{payload.get('dry_run')}**")
    out.append("")
    out.append(_trends_md([Trend(**t) for t in payload.get("trends", [])]))
    out.append("")
    out.append(_posts_md([Post(**p) for p in payload.get("posts", [])]))
    out.append("")
    results = payload.get("results", [])
    out.append(f"## Publish results ({len(results)})")
    for r in results:
        flag = "ok" if r.get("success") else "FAIL"
        out.append(f"- [{flag}] {r.get('platform')} `{r.get('post_id')}` "
                   f"remote=`{r.get('remote_id') or '-'}` err={r.get('error') or '-'}")
    return "\n".join(out)
