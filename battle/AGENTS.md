# battle

对战引擎。改规则或时机时同步本文件。不要整份读取 `index/cards_by_id.json`。

## 分层

- 对局：`engine.py` 处理动作与合法性，`state.py` 保存局面。`rooms.py`、`routes.py`、`matchmaking.py` 管房间和接口。另有 `replay.py`、`spectator.py`、`rank.py`。
- 卡组合法：`official_restriction.py` 读取 `index/official_restriction_list.json`。玩家提交的卡组若含已生效的官方禁用卡、超过张数的限制卡或禁用组合，房间、匹配、排位和卡组写入都会拒绝。`index/set_legality.json` 里的发售日和比赛合法日不再挡休闲、房间、AI 或排位；卡库里的卡任意一天都能打。列在该表里的系列仍然要有可执行的对战效果数据，没有效果数据的卡继续挡下。指定的 AI 卡组在开房时走同一条效果检查。`OPCG_BATTLE_TODAY` 不再改变日期，设了也无效。
- 效果：`effects.py`、`effect_library.py`、`effect_schema.py`、`effect_fidelity.py`、`effect_audit.py`。
- AI：`ai.py`（启发式打分）、`ai_search.py`（前瞻搜索）、`ai_decks.py`。`ai.pick_ai_action_smart` 先让启发式给所有合法动作打分，再交给 `ai_search.search_main_action`：取前 4 个候选，各复制局面（每个候选试 2 种随机发牌）、把对手手牌/牌库/背面生命和自己牌库重新随机发（不偷看），用启发式替双方下到当前回合结束（防守和效果选择下到自己下回合开始），按 `_WEIGHTS` 胜率预测打分，取平均最好的。自己主要阶段、挡格/反击、效果选目标/检索/可选效果都会搜。每步最多 0.8 秒（`_BUDGET_SEC`），时间到只比较完整抽样过的结果。环境变量 `OPCG_AI_SEARCH=0` 可以整个关掉搜索，退回纯启发式。
- AI 调参：`scripts/ai_arena.py`（先 `snapshot <名>` 冻结当前 AI，再让工作区版本和它换座位对打；结果 JSONL 可续跑，`<out>.feats` 可用来重训 `_WEIGHTS`）。
- 规则：`rules/catalog.py` 记录规则条目和实现状态，`rules/checkpoints.py` 是规则处理点，`rules/timings.py` 把关键词时机映射到引擎 timing。

## 效果数据

默认是脚本模式（环境变量 `BATTLE_EFFECT_SOURCE` 没设或设成 `scripts`）：

- 每张卡的效果写在 `battle/card_scripts/<系列>.json`，由 `card_scripts.py` 读取。对局时不再解析卡面文字，也不读旧的覆盖和 `card_effects.json`。
- 每条脚本带 `fingerprint`（官方英文卡面文字的指纹，没有英文就用繁中）。官方改了文字，指纹对不上，这张卡就不能放进卡组，直到有人重新核对。
- 有文字的卡要有 `"status": "reviewed"` 的脚本才能进卡组；白板卡直接可用；`"unsupported"` 的卡在 `notes` 写原因，暂时挡下。平行卡（`-P1`、`-R1` 等）沿用本卡脚本。
- 脚本在进程启动时读一次，之后不热重载，所以进行中的对局效果不会中途改变。卡表热重载（PR 83）不受影响。
- 脚本用引擎现有的 timing 和 op 词汇。卡面写「可以」的地方用 `"optional": true`，不要靠文字猜。
- 写法和流程：`python scripts/card_script_tool.py draft <卡号>` 看官方文字、指纹和旧版猜测（只作参考），脚本写在 `battle/card_scripts/src/<系列>.py`（共用写法在 `src/common.py`），用 `python scripts/build_card_scripts.py <系列>` 生成 JSON（会盖上当前官方文字的指纹）；写好后在 `battle/tests/scripts/test_script_<系列>_<颜色>.py` 加 `test_<卡号>_*` 运行测试。`test_card_scripts_valid.py` 会检查指纹、schema 有没有丢键、卡面每个【时机】都有对应脚本、每张 reviewed 卡都有测试。
- 顺序：按发行从新到旧写（Jayden 2026-12-08 决定）。

旧模式（`BATTLE_EFFECT_SOURCE=legacy`）保留原来的文字解析：人工覆盖写在 `index/card_effect_overrides.json`，由 `effect_library.py` 读取。用 `rg` 查单卡，不要整份打开。旧测试在 `battle/tests/conftest.py` 里固定跑旧模式，`battle/tests/scripts/` 下跑脚本模式。

## 测试

在仓库根目录：

```bash
python -m pytest battle/tests
python -m pytest battle/tests/test_rules_checkpoints.py
python -m pytest battle/tests/scripts   # 卡牌脚本
```

改某张卡的效果后，跑对应的 `battle/tests/test_<id>.py`。改时机或规则处理点时，再跑 `test_rules_checkpoints.py`。根目录 `tests/` 测的是 API 和同步，不能代替这里的对局测试。

`rules/timings.py` 里的 timing 字符串要和 `effect_schema.py` 保持一致。改一边时核对另一边，并更新本文件的分层说明。

不要在本目录改前端或 API 路由以外的展示文案。对战页面在 `frontend/src/app/play`。本文件只描述引擎分层和测试，不记录单卡效果。

单卡覆盖用 `rg` 查 `index/card_effect_overrides.json`。AI 选着的测试在 `battle/tests/test_ai_heuristic.py`。
