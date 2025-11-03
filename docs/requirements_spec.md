# 中药划价系统 需求规范（执行版）

本规范汇总现阶段确定的业务规则、数据模型与验收用例，作为后续开发与变更的依据。若与实现不一致，以本文件为准（并在实现中对齐）。

## 1. 目标与范围
- 目标：在单机离线环境完成中药划价、处方保存、会员折扣、统计与数据备份。
- 范围内：药材管理（含导入/导出、拼音与同义词检索）、患者/会员管理、处方编辑与定价、月/年与会员统计、备份。
- 不在范围：处方打印/PDF、云端同步、权限与账号、多终端实时共享（后续可评估）。

## 2. 页面与流程
- 页面
  - `/` 首页：今日处方数与金额概览，快捷入口。
  - `/herbs` 药材列表/检索；`/herbs/new` 新增；`/herbs/{id}/edit` 编辑；导入/导出。
  - `/members` 会员列表/新增/编辑/删除。
  - `/patients` 患者列表/新增/编辑/删除。
  - `/prescriptions/new` 开方；`/prescriptions/{id}` 查看详情。
  - `/stats` 统计（按月/年，支持按会员过滤）。
  - `/backup` 数据备份。
- 典型流程（开方）
  1) 选择已有患者或录入新患者（可绑定会员）。
  2) 添加处方明细：药材检索→选择→默认克数10g→可修改。
  3) 设定贴数（默认7付/疗程）、代煎费（默认2元/付），如为会员可设置折扣或临时覆盖。
  4) 实时计算小计与总价→保存→跳转到详情页。

## 3. 数据模型（字段/类型/默认/约束）
- herbs（药材）
  - `name_cn` string 必填、唯一（中文名）
  - `unit_price_yuan_per_g` int 默认0（单位：元/克，整数）
  - `synonyms` string 可空；同义词以分号`;`分隔
  - `pinyin_full` string 自动生成，可编辑导入覆盖
  - `pinyin_abbr` string 自动生成（首字母），可编辑导入覆盖
  - 其他：`category?`、`note?`、`created_at`、`updated_at`

- members（会员）
  - `name` string 必填；`phone?`、`gender?`、`birthdate?`
  - `discount_rate?` int ∈[0,100]，可空（空表示不打折）

- patients（患者）
  - `name` string 必填；`age?` int；`gender?`；`phone?`；`member_id?` 关联 members

- prescriptions（处方）
  - `patient_id` 必填；`visit_date` YYYY-MM-DD
  - `doses` int 默认7（贴/付数）
  - `decoction_fee_per_dose_yuan` int 默认2（按付计费）
  - `member_discount_rate?` int ∈[0,100]（可临时覆盖）
  - `subtotal_yuan` int（折扣后、未加代煎费）
  - `total_yuan` int（最终总价）

- prescription_items（处方明细）
  - `herb_id?` 关联 herbs；`herb_name_snapshot` string（名称快照）
  - `grams` int 默认10；`unit_price_yuan_per_g` int；`line_total_yuan` int（未乘贴数）

- backups
  - `file_path` string；`created_at`

说明：明细保存“药名与单价快照”，历史处方不受后续改价影响。

## 4. 业务规则（数字化定义）
- 计价顺序
  1) 行价：`line = grams × unit_price_yuan_per_g`（单位：元）
  2) 明细小计：`line_sum = Σ line`
  3) 贴数：`subtotal_raw = line_sum × doses`
  4) 折扣：若存在折扣率`r`（0–100），`subtotal = ceil(subtotal_raw × r/100)`（向上取整到“元”）
      - 折扣优先级：处方临时覆盖 > 患者绑定会员折扣 > 无折扣
  5) 代煎费：`decoction_total = doses × decoction_fee_per_dose_yuan`
  6) 总价：`total = subtotal + decoction_total`
- 默认值：`grams=10`，`doses=7`，`decoction_fee_per_dose_yuan=2`
- 单价精度：药材单价以1位小数记录（元/克）。
- 金额类型：最终总价以整数“元”记录；在计算完总价后采用“四舍五入（ROUND_HALF_UP）”转为整数，其余中间步骤保留小数（小计至少保留到2位小数）。
- 检索与同义词：
  - 检索键：`name_cn`/`pinyin_full`/`pinyin_abbr`/`synonyms` 均可 LIKE 命中。
  - 模糊：若检索词为 ASCII（拼音/首字母），使用 Levenshtein 对 pinyin_abbr 做“排序优化”，不做阈值过滤（先 LIKE 后按距离排序）。
  - 同义词：`synonyms` 以`;`分隔，检索时可被 LIKE 命中，展示主名称。

## 5. 导入/导出
- CSV 列：`name_cn, unit_price_yuan_per_g, synonyms, category, note, [pinyin_full], [pinyin_abbr]`
- 更新规则：以 `name_cn` 为唯一键；存在则更新，不存在则新增。
- 为空时拼音：若 `pinyin_full/pinyin_abbr` 缺失，系统自动生成。
- 示例行：
  - `黄芪,3,北芪;黄耆,,强身益气,huangqi,hq`
  - `当归,4,秦归,,补血活血,danggui,dg`

## 6. 统计口径
- 时间维度：按 `prescriptions.visit_date` 聚合。
- 周期：`period=month|year`；month 需提供 `year+month`；year 仅 `year`。
- 会员筛选：按 `patients.member_id` 过滤（为空则视为非会员）。
- 输出：处方数 `count`、总金额 `sum(total_yuan)`、处方列表明细。

## 7. 备份
- 方式：点击“立即备份”将 `data/clinic.db` 复制到 `data/backups/YYYYMMDD_HHMMSS/clinic.db` 并记录数据库。
- 保留策略：当前为手动清理（后续可加入“仅保留最近 N 份”的自动清理）。

## 8. 非功能与部署
- 运行：离线、Windows 7+；本地 Web（FastAPI+SQLite），浏览器访问 `http://127.0.0.1:8000`。
- 数据：SQLite 文件位于 `data/clinic.db`；静态与模板位于 `static/` 与 `templates/`。
- 打包：后续使用 PyInstaller 生成单 EXE（若需 Win7 兼容，建议 Python 3.8/3.9 环境打包）。

## 9. 验收用例（必须通过）
1) 定价与向上取整（含折扣与代煎费）
   - 输入：两味药 A(3元/克)10g、B(5元/克)10g；`doses=7`；`decoction_fee=2`；`discount=90%`。
   - 计算：行和=10×3+10×5=80；小计原值=80×7=560；折扣后=ceil(560×0.9)=ceil(504)=504；代煎费=7×2=14；总价=518。
   - 期望：保存后详情页显示小计=504，总价=518。
2) 无折扣
   - 输入：同上，去掉折扣。
   - 期望：小计=560，总价=574。
3) 默认值
   - 输入：添加一味药，未改克数；`doses` 不填；`decoction_fee` 不填。
   - 期望：克数默认10，`doses=7`，`decoction_fee=2`，计算正确。
4) 会员折扣优先级
   - 已有会员折扣为80%；处方临时填写90%。
   - 期望：采用处方“90%”进行计算。
5) 拼音首字母与同义词检索
   - 输入：在药材搜索输入 `hq`。
   - 数据：存在“黄芪”，同义词“北芪”。
   - 期望：可搜索命中“黄芪”（同义词命中亦返回主名），结果按首字母距离更优先显示。
6) 导入/导出
   - 导出 CSV 应含所有列；导入相同 `name_cn` 行应更新单价与拼音。

## 10. 术语
- 付/贴：本文中等价，均表示 `doses`。
- 折扣率：整数百分比（例：90 表示九折）。

## 11. 变更记录
- v0.1 初稿：基于已实现的 MVP 填充，确立定价、默认值与检索规则。
