# Per-platform formatting

The content engine reads [configs/platforms.yaml](../configs/platforms.yaml)
and tunes each post to the chosen platform.

| Platform | Char limit | Hashtag cap | Notes |
| --- | --- | --- | --- |
| `twitter` (alias `x`) | 280 | 3 | Punchy first line; one link allowed inline. |
| `instagram` | 2200 | 30 | Captions can't be tappable links — use bio/linktree. |
| `linkedin` | 3000 | 5 | Thoughtful, professional. Paragraph breaks. |
| `tiktok` | 2200 | 5 | First line must hook in <8 words. Audio matters. |
| `youtube` | 5000 | 15 | SEO-aware description, links allowed. |

## Adding a platform

1. Add an entry under `platforms:` in `configs/platforms.yaml`.
2. Add the new literal to `Platform` in
   [src/smm_ai/models.py](../src/smm_ai/models.py).
3. Add slots to `configs/schedule_rules.yaml::slots` and a min-gap.
4. Wire a publisher plugin (or use `log` / `dry_run`).

That's it — the orchestrator picks up the new platform automatically.
