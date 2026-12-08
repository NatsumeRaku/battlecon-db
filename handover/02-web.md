# 02 · 网页层交接

## 1. 三个页面，三份模板

| 模板 | 产物 | 内容 |
|---|---|---|
| `docs/_index_template.html` | `docs/browse.html` | 卡库查询：单卡详情、编辑器、建议、其他译法、emoji 模式 |
| `docs/_home_template.html` | `docs/index.html` | 总览：斗士网格（按系列/难度分组）、公共牌池、核验徽章 |
| `docs/_fighter_template.html` | `docs/fighter.html` | 斗士页：①斗士信息（读 tuckbox）②终结技 ③风格 ④招式 ⑤非卡配件与立像 |
| `docs/_boss_template.html` | `docs/boss.html` | Boss 页（架势/套路/设置三类卡） |

其余静态资源：`docs/assets/`（图标、字体、立绘、`nsrc.js`、符号/面板图）、`docs/fonts/`。

另有两个**独立页面**（不是从模板生成，直接入库）：

- `docs/review.html`：修正审核台（读 `docs/suggestions.json`，`PASS_HASH` 是口令校验的 sha256；可直接改 `status`：pending/accepted/rejected）。
- `docs/suggestions.json`：建议数据，结构 `{version, updatedAt, suggestions:[{sid, target:{tree,card,field}, author:{kind,label}, submittedAt, status, old, new}]}`；`target.field` 用 `effects.<index>.text` 或 `name_zh` 这类路径。

**生成物（`browse.html`/`index.html`/`fighter.html`/`battlecon.db`）不入库**，由 CI 生成；`docs/*` 在 `.gitignore` 里，模板白名单例外。

## 2. 构建注入

`_build_index.py` 在 `</body>` 前注入：

- `window.__SUG__`：建议（来自 `docs/suggestions.json`，构建时注入）
- `window.__NSRC__`：译名溯源（`译名来源.json` 的 `byKey` + `alts`，用于名字后的小圆点与「其他译法」）
- `window.__VERIFIED__`：已核验斗士（`斗士核验状态.json` 的 zh 块）
- 构建 sha，用于线上核对版本

改这些数据后不需要改模板，重新构建即可。

`docs/app-export.json` 是 APP 只读数据包（`scripts/export_app.py` 生成），不是手工维护文件；字段与 `schema_version` 见 `handover/09-app-plan.md`。

## 3. 视觉与字体

- 中文卡名：`BC YouShe`（仅斗士名用）；正文/公共牌名/非斗士标签：`BC SourceSerifCN`；stats 四栏文字为深色无描边。
- 亮/暗主题、手机（≤640px）都要过一遍；深链 `?tree=zh&id=0113`、离线 `file://` 都要能用。
- 符号：`convention/符号映射表.md` 定义每个存储标签在「emoji 模式」下映射成什么符号；emoji 转换规则在模板里的 `EMO_RULES`/`emoHtml()`，**顺序敏感**（先数值/术语，再时点占位）。

## 4. 交互特性（容易被当成 bug 的地方）

- 「建议」「直接修正」「其他译法」是三个模式按钮；编辑框会在提交时把内容发到 FormSubmit 邮箱，不写库。
- 「模板模式」默认开启（2026-12 最近改动），`?tpl=0` 或 `localStorage` 可关。
- 筛选栏默认折叠，状态存 `localStorage['bcfilters']`。
- 总览页「斗士 / 公共」切换、卡池按系列分组；已核验斗士磁贴带 `.verified` 类。

## 5. 立绘系统（改动最多的区域）

- 文件：`docs/assets/figures/<4位id>.webp`，**统一 650×950**；`manifest.json` 每项 `{kind, file, w, h}`。
- 几何约定（2026-12 定稿，101 张通用）：
  - 卡面本体：`y = 0 → 931`
  - 卡面自带英文名条：`y = 835 → 931`
  - `y = 931 → 950`：统一 19px 深色底
  - 例外：`2101–2104`（DIY 杀戮尖塔宣传图）无名称条，整幅是画
- `artpos.json`：按**旧图**拟合的 `{x,y,s}` 定位参数，共 91 条。**图重切过之后这些参数已对不上**，接手后要么重新拟合，要么在模板里改成纯 CSS（`transform: scale(1.1377); transform-origin: 50% 0`）。
- 生产流程（可复用）：`_refs/art/final-cards/`（唯一真源）→ `scripts/to_webp.py` 出 WebP → 按 `_plans/figures-map.json` 回写 id 命名的 `figures/*.webp`。**每次从 final-cards 全量重建，不要增量复用中间目录**。

## 6. 已知未落地

- browse 卡框里露出了卡面自带的英文名条（中文名叠在上面）；待办见 `_plans/inbox-frontend.md`（2026-12-08 那条）。
- `artpos.json` 与新图不匹配（见上）。
- DIY 四系列立绘只做了 2101–2104。
