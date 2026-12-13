# my_ppt v0.6.0

用于科研与技术 PPT 的**内容优先型**写作、科研图表选择、数据色阶和整套演示主题配色、算法图选择及版式优化。不是固定排版插件，而是一套可解释的设计决策方法。

## 使用

将此文件夹以 `my_ppt` 为目录名放入支持本地 Agent Skill 的 Skills 路径，在制作或修改 PPT 时调用 `my_ppt`。

主要入口为 `SKILL.md`。详细规则按需参考 `references/`，候选布局与配色脚本位于 `scripts/`。

```bash
python scripts/choose_layout.py examples/data_trend.json
python scripts/choose_layout.py examples/algorithm_pipeline.json
python scripts/choose_layout.py examples/algorithm_architecture.json
python scripts/choose_palette.py --theme cell --semantics categorical --groups 4
python scripts/choose_palette.py --theme power --semantics diverging --center 0
```

文件夹中所附用户示例图仅用于内部设计参考，不作为可核验科研结果或外部素材使用。工具未自动安装到任何软件或个人账户，需在目标环境中由用户选择安装/使用。

## v0.6.0 更新：贯穿式导航与核心机制深度

- 基于真实19页开题答辩复盘，在 P1/P2 增加强制独立目录、主体页全栏目导航与唯一当前高亮、章节映射、母版安全区和机制深度要求。
- 新增 `references/deck-navigation-and-visual-depth.md`、`references/v0.6-case-review.md` 和用户提供的导航参考图；保留既有配色、图型与构图资源。
- 新增实际 PPTX 导航结构检查：`python scripts/check_navigation.py final.pptx navigation_manifest.json`，需 `python-pptx`；按 `examples/navigation_manifest.json` 记录实际页序并命名形状，支持明确不适用例外。测试 `python scripts/test_navigation.py`。自动检查仅验证结构/显式样式，不能替代实际渲染。
- 对模板已有复杂导航可逐页人工核验，不能虚报脚本通过。压缩包未自动安装，执行效果需在实际生成环境验证。

## v0.5.0 更新：竞赛表达与强制执行

- 以新版 `SKILL.md` 的 P0–P3 执行协议为准；原有参考资料与脚本只提供辅助，不能豁免质量门禁。
- `references/selection-framework.md` 增加关键页候选竞争和七项正式评分；旧脚本仍为六项启发式初筛，不代表正式评分或审核通过。
- `references/qa-rubric.md` 增加整套叙事、信息型视觉、反模板退化、真实证据、演讲备注与实际渲染门禁。
- `references/case-library.md` 增加十份竞赛作品的可复用方法与反例。只整理表达规律，不附带竞赛作品原件或搬用其专有素材。
- 原有八类构图、科研图型、配色、示例图片、脚本与测试均保留。

升级：将完整的 `my_ppt` 文件夹放入 Skills 路径；保持 `SKILL.md` 和相对路径资源位于同一根目录。按所用 Agent 的技能安装规则重新加载。压缩包本身不会自动安装，也不能保证模型一定执行；须结合实际 PPT 渲染审核。

## 案例覆盖情况

- 第一批四组：1/2/5/6 张图片组织与叙述重构。
- 第二批四组：需求、技术瓶颈、研究路线、能效精度平衡的上下版改造。
- 第三批：已加入多构图选型逻辑；新截图文件暂不可读取，八个具体构图的逐张案例审计尚未完成。

## v0.4 更新：五组配色及科研图型

- 通过用户所给五张色彩启发板提炼 Nature-inspired、Cell-inspired、Climate-inspired、Power-inspired、Energy-inspired 配色体系。它们是独立设计参考，**不是期刊官方视觉规范**，亦不代表其展示的示例图表是实测数据。
- 通过 `references/color-palette-system.md` 区分整套 PPT 的主题色与图表的定性、顺序、发散编码色。附 5 组 HEX 主色、角色映射、推荐场景与视觉审计规则。
- `references/scientific-chart-catalog.md` 提炼科研图型（UMAP、热力、火山、小提琴、空间分布、发电调度、网络、流程、Ragone、参数敏感性等）的适用条件和科学约束。
- `assets/palette-contact-sheet.png` 是自主绘制的简洁色卡，未复制期刊封面；`assets/palettes.json` 用于脚本读取。
- `scripts/choose_palette.py` 仅提出配色候选，**不能**推断数据是否满足某一图型、是否有显著性或是否存在因果关系。

## 案例范围提示

此前未能完整审计的第三批“多构图”截图仍以通用规则表示，不能将未逐张确认的细节写成已核验事实。本次五张配色板均已直接检查。
