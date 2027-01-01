# OPCG Assistant

OPTCG 工具站：Python API 加 Next.js 前端，界面为繁中、简中、英文。

先看本页。标注为大文件的 JSON 和生成文件只用 `rg` 查，不要整份读。

## 目录地图

| 路径 | 内容 |
|---|---|
| `app.py` | FastAPI：卡牌、卡组、价格、图片、领袖统计（`/topdecks/leaders`）、环境排行和卡片使用率（`/topdecks/ranking`、`/topdecks/card-usage`，计算在 `topdecks_usage.py`）、邮件提醒设置（`/alerts/*`） |
| `card_alerts.py` | 新卡、关注卡价格邮件提醒（opt-in，`CARD_ALERTS_ENABLED` 关时不发信），表在 `meta/auth.db` |
| `sync_*.py`、`sync_daily_pipeline.py` | 每日数据同步（在仓库根目录） |
| `battle/` | 对战引擎，见 `battle/AGENTS.md` |
| `frontend/` | Next.js 15，见 `frontend/AGENTS.md`。主要页面另有 `/en`、`/zh-hans` 网址（hreflang），领袖页在 `/leaders`，环境牌组排行在 `/tier-list`。另有不索引的 `/internal/exclude-me`。`/fx.json` 提供日圆参考汇率（价格旁的当地货币约值）。对战在 `/play`（noindex，不进 sitemap） |
| `frontend/src/locales/` | 三语文案，见该目录 `AGENTS.md` |
| `scripts/` | 效果审计、后台、卡图脚本，见 `scripts/AGENTS.md` |
| `meta/` | 报告和评测产物，见 `meta/AGENTS.md` |
| `index/` | 卡牌索引 JSON |
| `tests/` | API 与同步的 Python 测试 |
| `forum/`、`analytics/` | 社区与访问统计 |
| `deploy/` | Caddy、systemd、每日同步壳脚本 |
| `preview/`、`static/` | 预览页和静态资源 |
| `.github/workflows/deploy.yml` | 推到 `main` 后部署到 VPS |

## 数据流

官方或第三方来源 → 根目录 `sync_official_cards.py`、`sync_yuyutei_catalog.py`、`sync_limitless.py` 等，由 `sync_daily_pipeline.py` 串起来 → `index/*.json` → `app.py` → `frontend/`。

`app.py` 运行中会发现 `index/cards_by_id.json` 被改写：每个请求最多每 60 秒看一次文件时间，变了就在后台线程重新载入（`reload_cards_index_if_changed`），读坏了保留旧资料。所以每日官方同步加的新卡不用重启就会出现。卡组页、系列列表、sitemap 用的 `frontend/src/generated/*` 仍是部署时生成的。

卡图 WebP 由 `scripts/generate_card_webp.py` 从 PNG 另存到 R2（不覆盖原 PNG）。列表页和单卡页异画缩略图用 manifest 里同一个 `?h=` 拼缩略图地址；单卡页主图用全尺寸 WebP。WebP 还没有时回退到 PNG。og:image、twitter:image、JSON-LD 仍用 PNG。sitemap 不列卡图（不加 `<image:image>`，避免把官方卡图送进图片搜索）。

对战效果默认读 `battle/card_scripts/*.json`（每卡人工脚本加测试，见 `battle/AGENTS.md`）。旧的文字解析路径（`scripts/compile_card_effects.py`、审计脚本、`index/card_effect_overrides.json`）只在 `BATTLE_EFFECT_SOURCE=legacy` 时使用。界面简中卡名由 `frontend/scripts/generate-hans-names.mjs` 写入 locale 生成文件和 `meta/name_hans_by_en.json`。

sitemap 分成 4 份：`/sitemap.xml` 是索引（`frontend/src/app/sitemap.xml/route.ts`），指向 `/sitemap/pages.xml`（功能页、系列、领袖）和 `/sitemap/cards-zh-hant.xml`、`cards-zh-hans.xml`、`cards-en.xml`（`frontend/src/app/sitemap.ts` 的 `generateSitemaps`，分区名在 `frontend/src/lib/sitemapSections.ts`）。每个多语言网址带 hreflang（繁、简、英、x-default）。DON!! 卡和异画卡页面不列。Search Console 里分开看每份的收录。

系列页 `/sets/[code]` 和发售日程 `/releases` 的名称、发售日、定价来自 `index/set_products.json`：`scripts/fetch_set_products.py` 读官方日文、英文、繁中产品页写出，手动跑，不在每日流水线里。官方公布新产品或改期后跑一次再提交。还没有官方卡表的包，种类数和每包张数手写在 `frontend/src/lib/announcedSets.ts`；写进去后，就算一张卡都没公开也会有 `/sets/[code]` 页。

sitemap 的单卡 `<lastmod>` 来自 `index/card_lastmod.json`：`scripts/update_card_lastmod.py` 对每张卡的索引行加图片 hash 取指纹，指纹变了才更新日期。改了 `index/cards_by_id.json` 或卡图 manifest 之后在仓库根跑一次再提交；`tests/test_card_lastmod_fresh.py` 会在过期时失败。构建时 `frontend/scripts/generate-card-ids.mjs` 把它写成 `frontend/src/generated/card-lastmod.json`。

价格同步用 `sync_yuyutei_catalog.py`：一天一轮读 yuyu-tei 约 72 个系列页，按 `index/yuyutei_listing_map.json` 把商品对到卡。`sync_yuyutei_prices.py` 是旧的逐卡搜寻，只留作共用函数和单卡排查，不要再用来扫全库（2026-12-24 因此被 403）。

邮件提醒：登录用户在价格页关注清单里开启，`scripts/send_card_alerts.py` 每日发信（`deploy/optcgassistant/run_daily_card_alerts.sh`，由部署时的 `enable_card_alerts.sh` 打开，每次最多寄 60 封）。

卡名搜索的外号和外文别称在 `index/card_nicknames.json`（手改这份即可增加角色）。日文卡名在 `index/card_names_ja.json`，由 `sync_card_names_ja.py` 从日本官方卡表写入，不进每日流水线。搜索读取卡上的 `name_ja` / `name_jp` 和这份侧车。

## 关键文件

- `app.py`：HTTP API
- `index/official_restriction_list.json`：官方禁用、限制与禁用组合（`official_restriction.py`）
- `index/set_legality.json`：仍列出系列发售日。对战不按这些日期挡卡；列在表里的系列要有可执行效果数据（`battle/set_legality.py` 与前端）
- `sync_daily_pipeline.py`：每日同步入口
- `battle/ai.py`：对战 AI 选着
- `frontend/src/lib/i18n.tsx`：界面语言

## 文档地图

- `scripts/README_EFFECTS.md`：效果编译、审计、修复循环
- `frontend/README.md`：本地 API 与前端开发
- `deploy/optcgassistant/README.txt`：VPS、Caddy、systemd
- `meta/effect_*.md`：效果审计报告（生成物，见 `meta/AGENTS.md`）

## 部署

`.github/workflows/deploy.yml` 在 `main` 上构建前端并同步到 VPS。连接用 GitHub Actions secrets `VPS_SSH_KEY`、`VPS_HOST`、`VPS_USER`（只写名字，值在仓库 Secrets 里）。站点与 API 的反代、服务文件在 `deploy/optcgassistant/`。`index/card_effects.json` 在服务器上由 `scripts/compile_card_effects.py` 生成，仓库里只留 0 字节占位。代码 rsync 排除该文件，以及 `index/card_effects.json.tmp`、`index/card_effects.json.new` 和原子写入的 `index/.card_effects.json.*.tmp`，因此部署不会覆盖它；这条 rsync 仍然不用 `--delete`，exclude 在以后加上 `--delete` 时也不会把服务器文件删掉。重启后若该文件缺失或为 0 字节，workflow 只打警告，不失败，不删除，也不重编译。每日官方同步先把 packs 里 R2 还没有的 `<ID>.png` 补上 R2，再从 R2 只补本地缺失的卡图（不覆盖已有文件），然后为还没有的 WebP 衍生图补 w200、w320 和全尺寸（失败只记日志），最后按 R2 对象体重建 manifest。衍生图文件名带内容哈希，manifest 解析会跳过它们，清单仍然只记 PNG 的哈希。卡页图片和 og:image 用的是部署时打进前端的那份 manifest：先拉 VPS 清单，只补上仓库里有而 VPS 没有的卡号（已有条目以 VPS 为准，不删不改），再构建，并把新卡号写回 VPS。每日同步不重新部署前端。代码 rsync 会用仓库里的 `index/cards_by_id.json` 覆盖服务器那份，所以部署最后会在后台（`nohup setsid`）再跑一次 `run_daily_official_sync.sh`，把提交之后同步进来的卡补回；它和 02:00 UTC 的 cron 共用一把 flock。

对战紧急开关：`deploy/optcgassistant/battle_switch.sh off|on|status` 改服务器 `.env` 的 `BATTLE_ENABLED` 并重启 `opcg-api`，用法见 `deploy/optcgassistant/README.txt`。前端另有构建时开关 `NEXT_PUBLIC_BATTLE_ENABLED`（`frontend/src/lib/siteFlags.ts`，由 `deploy.yml` 读仓库变量 `BATTLE_ENABLED`，默认开），关时隐藏 `/play` 入口，`/play` 页面显示暂停提示，排行榜保留。

## 大文件

不要整份读取：

- `index/*.json`（含 `cards_by_id.json`、`card_effect_overrides.json`）
- `meta/*.json`（效果报告、`ai_eval_*.json`）
- `frontend/src/locales/*.generated.ts`

目录职责的同步表在根 `AGENTS.md`。

结构安排参考了 Elisa 的分层说明方式，正文是按本仓库写的。
