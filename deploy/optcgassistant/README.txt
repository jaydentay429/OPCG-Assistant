optcgassistant.com — Ubuntu 24.04 部署备忘
========================================

DNS（A 记录指向 VPS。地址是 GitHub Actions secret VPS_HOST，文档里写成 <VPS_IP>）
  A  @     → <VPS_IP>
  A  www   → <VPS_IP>
  A  api   → <VPS_IP>

代码目录（推荐，无空格）
  /opt/opcg/app
  = 本仓库根目录内的全部内容（含 app.py、frontend/、deploy/、cards/、meta/ 等）。

一次性准备（在 VPS 上）
  # 登录用户是 GitHub Actions secret VPS_USER，文档里写成 <DEPLOY_USER>
  sudo mkdir -p /opt/opcg/app && sudo chown <DEPLOY_USER>:<DEPLOY_USER> /opt/opcg/app
  # 用 git clone + 拷贝，或 scp/rsync 把整个仓库同步到 /opt/opcg/app

  cd /opt/opcg/app
  bash deploy/optcgassistant/SETUP.sh

前端构建（Next.js）
  cd /opt/opcg/app/frontend
  # 需要 Node 20+
  # 务必显式设置生产 API（勿用 .env.local 里的 127.0.0.1，否则线上 Failed to fetch）
  NEXT_PUBLIC_API_BASE_URL=https://api.optcgassistant.com npm ci
  NEXT_PUBLIC_API_BASE_URL=https://api.optcgassistant.com \
  NEXT_PUBLIC_PACKS_CDN_URL=https://img.optcgassistant.com npm run build
  # 本机打生产包同样要带上一行；验收：产物里应有 api.optcgassistant.com 作为主 API_BASE
  # standalone 产物供 opcg-web.service 使用
  sudo cp deploy/optcgassistant/opcg-web.service /etc/systemd/system/
  sudo systemctl daemon-reload
  sudo systemctl enable --now opcg-web

HTTPS 与反代
  SETUP 会把 deploy/optcgassistant/Caddyfile 装到 /etc/caddy/Caddyfile
  - https://optcgassistant.com 与 https://www.optcgassistant.com → Next.js :3000
  - https://api.optcgassistant.com → FastAPI :8000

切流说明
  1. 本项目已完全切至 Next.js + FastAPI。
  2. 验收四页 + 登录 + 拍照识卡后，保持 opcg-web 指向 :3000。

环境变量
  首次运行会从 env.production.example 复制 .env；请检查并与线上域名一致。
  若 pip 缺依赖，在 /opt/opcg/app/.venv 里补装（可与本机 pip freeze 对照）。

常用命令
  sudo systemctl status opcg-api opcg-web caddy
  sudo journalctl -u opcg-api -f
  sudo journalctl -u opcg-web -f

日常更新
  生产部署是推到 main，由 .github/workflows/deploy.yml 完成。
  workflow 实际使用的 GitHub Actions secrets（只写名字，不写值）：
    VPS_SSH_KEY   SSH 私钥。runner 运行时写到 ~/.ssh/deploy_key，结束后删除
    VPS_HOST      主机，文档里写成 <VPS_IP>
    VPS_USER      登录用户，文档里写成 <DEPLOY_USER>
  下面的手动 rsync / ssh / scp 只用占位符 <DEPLOY_USER>@<VPS_IP>。
  本机仓库根写成 <LOCAL_REPO>。不要写端口、密钥文件路径或真实账号。

  # 1) 本地构建前端
  cd frontend
  NEXT_PUBLIC_API_BASE_URL=https://api.optcgassistant.com \
  NEXT_PUBLIC_PACKS_CDN_URL=https://img.optcgassistant.com npm run build
  mkdir -p .next/standalone/.next
  rm -rf .next/standalone/.next/static .next/standalone/public
  cp -R .next/static .next/standalone/.next/static
  cp -R public .next/standalone/public

  # 2) 同步代码（务必排除 .env、用户数据、以及 VPS 正在写的市价）
  #    图片：浏览器优先 img.optcgassistant.com（CDN）；API /packs/ 作 fallback。
  #    卡图文件在 VPS /opt/opcg/app/packs/ + R2；缺图在 VPS 跑 sync_card_images。
  #    index/card_effects.json 只在 VPS 上由 scripts/compile_card_effects.py 生成。
  #    仓库里是 0 字节占位。下面这条 rsync 带 --delete，必须排除该文件及其
  #    .tmp / .new，以及原子写入产生的 .card_effects.json.*.tmp，否则会覆盖或删掉服务器副本。
  #    部署不要重编译，也不要加 --llm。
  rsync -avz --delete \
    --exclude '.venv' --exclude '__pycache__/' --exclude '.git' --exclude '.DS_Store' \
    --exclude '.env' --exclude 'packs/' --exclude 'preview/images/' --exclude 'rclone*' \
    --exclude 'frontend/node_modules/' --exclude 'frontend/.next/' \
    --exclude 'meta/auth.db' --exclude 'meta/rank.db' --exclude 'meta/forum.db' --exclude 'meta/topdecks_likes.db' --exclude 'meta/card_comments.db' --exclude 'meta/user_*.json' \
    --exclude 'meta/analytics.db' --exclude 'meta/analytics.db-*' \
    --exclude 'meta/replays/' \
    --exclude 'meta/market_prices.json' --exclude 'meta/yuyu_sync_cursor.json' \
    --exclude 'meta/photo_hash_index.json' --exclude 'meta/photo_clip_index.npz' \
    --exclude 'index/card_effects.json' --exclude 'index/card_effects.json.tmp' \
    --exclude 'index/card_effects.json.new' --exclude 'index/.card_effects.json.*.tmp' \
    "<LOCAL_REPO>/" \
    <DEPLOY_USER>@<VPS_IP>:/opt/opcg/app/
  rsync -avz --delete frontend/.next/standalone/ <DEPLOY_USER>@<VPS_IP>:/opt/opcg/app/frontend/.next/standalone/
  rsync -avz --delete frontend/.next/static/ <DEPLOY_USER>@<VPS_IP>:/opt/opcg/app/frontend/.next/static/
  rsync -avz --delete frontend/public/ <DEPLOY_USER>@<VPS_IP>:/opt/opcg/app/frontend/public/

  # 3) 依赖（尤其 OpenCC：缺了会导致简繁特征搜索失效）+ unit + 重启
  #    注意：不要 kill 正在跑的 sync_yuyutei_prices / sync_card_images
  ssh <DEPLOY_USER>@<VPS_IP> 'cd /opt/opcg/app && .venv/bin/pip install -r requirements.txt && \
    cp deploy/optcgassistant/opcg-api.service /etc/systemd/system/opcg-api.service && \
    systemctl daemon-reload && systemctl restart opcg-api opcg-web'

  # 4) 快速验收
  curl -sS https://api.optcgassistant.com/ | head
  # 期望含 "opencc": true 与 priced_count

比赛卡组（ONE PIECE TOP DECKS）
  # 本机或 VPS 同步 Japan/Asia + English 全部 meta：
  cd /opt/opcg/app   # 或本机仓库根目录
  .venv/bin/python sync_topdecks.py            # 增量：只抓 modified 有变的 meta
  .venv/bin/python sync_topdecks.py --full     # 强制全量重抓
  # 产出：meta/topdecks_decks.json（部署时需 rsync 带上；勿排除）
  # API：GET /topdecks/meta 、/topdecks/decks 、/topdecks/decks/{id}（按 mtime 自动热加载）
  # 每日自动同步（VPS cron，14:00 HKT / 06:00 UTC）：
  bash /opt/opcg/app/deploy/optcgassistant/run_daily_topdecks_sync.sh
  日志：/opt/opcg/logs/daily_topdecks_latest.log
  crontab:（用 bash 调用，避免脚本丢 +x 时 Permission denied）
    0 6 * * * bash /opt/opcg/app/deploy/optcgassistant/run_daily_topdecks_sync.sh >> /opt/opcg/logs/daily_topdecks_cron.log 2>&1
  # 页面注明来源 onepiecetopdecks.com

预览卡（官网 cardlist 尚未上架时，例如 OP17）
  本机：python sync_preview_cards.py --set OP17
  同步代码后在 VPS 再跑同一条（不要 rsync packs/ 或 preview/images/）
  官网 cardlist 有该系列后：
    python sync_official_cards.py --with-images
    python sync_card_images.py --overwrite-preview

价格同步（VPS cron 每 2 小时叫一次，脚本自己限制成一天只抓一轮）
  2027-01-01 起改用 sync_yuyutei_catalog.py：逐个打开 yuyu-tei 的系列页（约 72 页，每页间隔 5 秒），
  一轮就有全店所有商品，不再按卡号逐张搜寻（以前一天几千次请求，2026-12-24 起服务器被回 403）。
  哪个商品对应哪张卡写在 index/yuyutei_listing_map.json（值为 null 表示核对过、没有对应商品，不显示价格）。
  - 403 或 429：立刻停，不改任何价格，20 小时内不再试。不要用代理绕过。
  - 抓到的商品少于对照表的 90%：视为页面不完整，不写入。
  - 新商品只在同系列里一对一时才自动对上，其余留空，等人工补进对照表。
  bash /opt/opcg/app/deploy/optcgassistant/run_daily_price_sync.sh
  用存好的快照写入（不连 yuyu-tei）：.venv/bin/python sync_yuyutei_catalog.py --from-listings <快照.json>
  日志：/opt/opcg/logs/daily_price_latest.log
  状态：/opt/opcg/app/meta/yuyu_catalog_state.json（VPS 本地）
  crontab 不用改：
    20 */2 * * * bash /opt/opcg/app/deploy/optcgassistant/run_daily_price_sync.sh >> /opt/opcg/logs/daily_price_cron.log 2>&1

每日官方卡表+卡图（VPS cron，10:00 HKT / 02:00 UTC）
  与抓价分开，避免 429 或官网超时把另一半一起杀掉。
  卡表写入本地 packs/ 之后、重建 card-image manifest 之前：
  1. scripts/copy_new_pack_images_to_r2.py 用 rclone copy --ignore-existing
     把 packs 里 R2 还没有的 <ID>.png 补到 OPCG_R2_RCLONE_REMOTE（不覆盖、不删除）。
  2. scripts/fill_missing_pack_images_from_r2.py 从同一 remote 把本地没有的
     卡图补回 packs/。只含 png/jpg/jpeg/webp/gif，排除「 2」重复文件、
     *-HEROINES-*、日期后缀备份，以及 generate_card_webp.py 的衍生图
     （<ID>.w320.<hash>.webp、<ID>.<hash>.webp）。本地已有文件保持不动，
     包括和 R2 内容不同的异画。
  3. scripts/generate_card_webp.py --packs --rclone-remote 为还没有的 WebP
     补 w200、w320 和全尺寸。R2_* 齐全时优先；没有时从该 rclone remote 的配置
     读取 access_key_id、secret_access_key、endpoint（见 env.production.example）。
     不删除、不覆盖 PNG。失败只记日志。
  manifest 哈希的是 R2 上的 PNG 对象体，解析时会跳过上面的衍生图文件名，
  所以清单仍然只记 PNG 的 ?h=。第 2 步不改变清单内容。
  这三步都放在 manifest 之前：今天的新图先进入 R2，WebP 用同一份字节的哈希，
  任一步失败仍然继续建清单。rclone 墙钟超时默认 1200 秒。
  bash /opt/opcg/app/deploy/optcgassistant/run_daily_official_sync.sh
  日志：/opt/opcg/logs/daily_official_latest.log
  crontab:
    0 2 * * * bash /opt/opcg/app/deploy/optcgassistant/run_daily_official_sync.sh >> /opt/opcg/logs/daily_official_cron.log 2>&1
  这次同步改的是 VPS 上的 manifest 源文件，并会把 R2 上有、packs 没有的 PNG 拉回
  /opt/opcg/app/packs/。API 的 /packs/<ID>.png 和 /images/card/<ID> 读这块磁盘，
  文件落地后即可访问，不用再部署。卡页和 og:image 不读这份源文件，它们用的是
  deploy.yml 构建时打进 Next 的那份。部署先拉 VPS 清单，只补仓库里有而 VPS
  没有的卡号（已有 hash 不改、不删），再用合并结果构建，并把新卡号写回 VPS。
  所以每日同步写上新 hash 之后，卡页仍要等下一次部署才不再显示「暫無圖片」。

每日流量日报邮件（VPS cron，00:05 HKT / 16:05 UTC）
  统计「昨天」香港时间的浏览量 / 独立访客，发到 ANALYTICS_REPORT_EMAIL。
  bash /opt/opcg/app/deploy/optcgassistant/run_daily_analytics_email.sh
  日志：/opt/opcg/logs/daily_analytics_latest.log
  crontab:
    5 16 * * * /opt/opcg/app/deploy/optcgassistant/run_daily_analytics_email.sh >> /opt/opcg/logs/daily_analytics_cron.log 2>&1
  发信走 Resend HTTPS（.env：RESEND_API_KEY + RESEND_FROM=OPCG Assistant <noreply@optcgassistant.com>）。
  域名 DNS：python3 scripts/configure_resend.py --api-key re_...  把打印的记录加到 Cloudflare（灰云）。
  测试：python3 scripts/configure_resend.py --api-key re_... --test-to you@example.com
  漏发补寄（本机有 Gmail SMTP 时）：
    scp <DEPLOY_USER>@<VPS_IP>:/opt/opcg/app/meta/analytics.db /tmp/opcg-analytics.db
    cd /opt/opcg/app && ANALYTICS_DB_FILE=/tmp/opcg-analytics.db .venv/bin/python scripts/send_daily_analytics_report.py --day YYYY-MM-DD
  .env 需配置：ANALYTICS_ENABLED=1、ANALYTICS_REPORT_EMAIL、以及排除名单
  ANALYTICS_EXCLUDE_VISITOR_IDS / USERNAMES / USER_IDS / EMAILS / IP_HASHES。
  ANALYTICS_EXCLUDE_ME_TOKEN 只放在服务器 .env，不要提交真实值。
  QA 和代理请求带 X-OPCG-Internal: 1，或 User-Agent 含 OPCG-Internal。
  按新规则重算最近几天（只读，不发信）：
    cd /opt/opcg/app && .venv/bin/python scripts/traffic_recount.py \
      --db /opt/opcg/app/meta/analytics.db --auth-db /opt/opcg/app/meta/auth.db

把线上价格拉回本机
  rsync -avz <DEPLOY_USER>@<VPS_IP>:/opt/opcg/app/meta/market_prices.json \
    "<LOCAL_REPO>/meta/market_prices.json"

卡图 CDN（img.optcgassistant.com）Cloudflare 缓存
  前端 CardImg 优先 img 子域；缺图才回退 api.../packs/ 与 /images/card/。
  若 cf-cache-status 长期为 DYNAMIC，在 Cloudflare → Rules → Cache Rules 新增：
    When: Hostname equals img.optcgassistant.com
    Then: Cache eligibility = Eligible for cache；Edge TTL = 7 days；Browser TTL = 7 days
  R2 公共桶也可在对象 metadata 设 Cache-Control: public, max-age=604800。
  验收：curl -sI https://img.optcgassistant.com/OP14-079.png | grep -i cf-cache
    第二次请求期望 HIT 或 STALE（非 DYNAMIC）。

卡牌邮件提醒（opt-in：只寄给自己勾选、且邮箱已验证的登录用户）
  用户在 /prices 的关注清单里开启「新卡」或「关注卡价格变动」。每封信带退订链接
  （$OPCG_SITE_URL/alerts/unsubscribe?token=...），邮件头也带 List-Unsubscribe，Gmail 等会显示退订按钮
  （POST /alerts/unsubscribe/one-click?token=...）。CARD_ALERTS_ENABLED 不为 1 时，设置面板不显示，
  脚本直接退出，不发信。
  开启：部署时 enable_card_alerts.sh 会在 .env 没有 CARD_ALERTS_ENABLED 这一行时写入 =1，并加上 crontab：
    10 12 * * * bash /opt/opcg/app/deploy/optcgassistant/run_daily_card_alerts.sh >> /opt/opcg/logs/daily_card_alerts_cron.log 2>&1
  （12:10 UTC = 20:10 MYT，避开价格同步。）
  关闭：把 .env 的 CARD_ALERTS_ENABLED 改成 0，再 systemctl restart opcg-api。以后部署不会改回 1。
  可选：CARD_ALERTS_PRICE_PCT=10（价格变动门槛）、CARD_ALERTS_MAX_EMAILS=60（每次最多寄几封）。
  Resend 免费方案整个账号每天 100 封、每月 3,000 封，注册验证、改密码、流量日报都算在内，所以要留余量。
  超过上限时日志有 WARNING：价格变动隔天会再寄，当天的新卡通知不会补寄。
  发信沿用 RESEND_API_KEY / RESEND_FROM。
  第一次运行只记下现有卡号（meta/card_alerts_state.json），不会把全部卡当成新卡寄出。
  试跑不发信：cd /opt/opcg/app && CARD_ALERTS_ENABLED=1 .venv/bin/python scripts/send_card_alerts.py --dry-run
  日志：/opt/opcg/logs/daily_card_alerts_latest.log

对战紧急开关（/play 与全部 /battle/* 路由）
  收到权利人通知、要立刻关掉对战时，在服务器上执行（DigitalOcean 网页 Console 也可以）：
    sudo bash /opt/opcg/app/deploy/optcgassistant/battle_switch.sh off
  重新打开：同一条命令把 off 换成 on。只看现况：换成 status。
  脚本只改 .env 里的 BATTLE_ENABLED 一行并重启 opcg-api；搜索、组牌、价格、论坛照常。
  关掉后 /battle/* 回 404（排行榜 /battle/rank/leaderboard、/battle/rank/elite 仍可读），WebSocket 拒绝握手，
  /play 显示「對戰練習暫停中」，不必重新部署前端。404 而不是 503：旧版对战页只在 404 时清掉房间、停止轮询。
  未设置 BATTLE_ENABLED 时后端视为关闭（宁可关着也不要误开）。

  前端开关（可选，隐藏导航里的「規則練習」入口）：GitHub 仓库 Settings → Secrets and variables → Actions →
  Variables，新增 BATTLE_ENABLED，值 0。下次部署时前端以 NEXT_PUBLIC_BATTLE_ENABLED=0 构建：导航、页脚、首页
  不再显示 /play，所有 /play 页面显示暂停提示（/play/rank 排行榜照常可看）。改回 1 或删除变量再部署即恢复。
  前端开关要重新部署才生效；紧急时先跑上面的服务器脚本（立即生效），前端开关等下次部署。

部署后的卡表补回
  GitHub Actions 部署会用仓库里的 index/cards_by_id.json 覆盖服务器那份。重启服务后，workflow 会在后台
  启动一次 run_daily_official_sync.sh（和每日 cron 共用锁，已经在跑就跳过），把提交之后官方新增的卡补回。
  API 每 60 秒检查一次 cards_by_id.json，文件变了自动重新载入，不需要重启。
  日志：/opt/opcg/logs/daily_official_latest.log
