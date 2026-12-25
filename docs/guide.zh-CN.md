# Agent Roundtable 简体中文使用指南

Agent Roundtable 帮助团队在修改软件前，邀请不同专业角色对技术或产品决策进行独立评审。0.13 版本包括 **250 个角色定义和 20 项工作流技能（Skills）**。每位实际参与的专家先提交独立意见，随后可对关键分歧进行有限的交叉质询，由主持人总结证据、备选方案、取舍、风险和验收标准。

它默认只进行评审，不会因为会议形成结论而自动编辑代码、访问生产环境或部署变更。本文涵盖安装、人员选择、会议流程、图形报告、可选的多模型 API 面板以及项目变更和容量评审。详细规范请参阅[英文主指南](quickstart.md)。


**0.13 候选版：** [创业蓝图](startup-blueprint.md) 新增 28 个角色，以及创业、会计准备和公司法律准备三种聚焦预设。输出仅为供审阅的草稿，法律、税务和会计决策须由合格专业人员审查。

**0.12 新增：** [本地项目概况](project-profile.md)、[私有会话历史](session-history.md)、[可选评审与预算控制](multi-model.md) 和[离线会议时间线](visual-report.md)。规划与展示不增加模型调用。0.11 新增： [开发项目创业评审](venture-readiness.md) 加入财务管理角色与离线建议性证据清单。自 0.10 起： 离线工作区与可视化报告支持英语、波斯语、阿拉伯语、简体中文和印地语，其中波斯语和阿拉伯语采用从右到左布局。[多宿主配置指南](host-compatibility.md) 提供可检查的本地导出；实际代理执行取决于宿主能力。[可选云端架构](cloud-architecture.md) 仅为设计，并未部署。

项目概况仅使用有限的已知本地文件标记来推荐团队，不代表完整架构分析，也不改变默认角色选择。盲审隐藏同伴的角色、供应商和模型标签，不保证匿名。结构化证据未经验证。token 阈值在调用之间检查；实际用量未知或冲突时停止后续调用，在途请求仍可能超限，因此不是硬性的费用上限。私有历史在受支持的 POSIX 系统上仅保存用户选定报告的元数据；继续工作是手动的，不会自动恢复模型调用。时间线显示已有记录的顺序，不是实时执行。

[产品功能与体验文案评审](product-copy-gate.md) 提供限定范围的清单和两个团队预设。

**区分三个目录。** 工具包检出目录用于运行安装、导出和生成命令；真实项目根目录用于安装或手动复制经过审阅的角色和技能；私有输出目录专门保存 HTML、JSON 策略和报告。示例路径必须替换为你实际控制的物理目录；不要把私有报告提交至 Git。从检出目录运行命令，然后在宿主客户端打开真实项目。

**非 Codex 宿主：** 查看[11 种目标的预览、导出和复制步骤](host-compatibility.md)。Claude Code、旧版 Gemini CLI、Antigravity 的导出含对应格式的角色定义；Cursor、Grok、Copilot、OpenCode 和通用目标只含技能及角色目录，不承诺原生代理。Claude Desktop Chat 通过独立可选的[本地 MCP 快照查看器](mcp-companion.md)查看报告，而非安装 Claude Code 代理。导出和协议经合成测试；真实宿主版本的发现、权限及独立执行需要另外核验。

[英文界面截图](assets/roster-ui.png) · [波斯语 RTL 界面](assets/roster-ui.fa.png) · [虚构报告](assets/visual-report.png)。


**版本通知：** [订阅 GitHub Releases 与版本检查指南](update-notifications.md)。在线检查需用户主动选择，不会自动轮询、下载或升级。


**0.12.1：** 所有响应已返回不等于决策就绪。证据不足或异议未解决时应保留待审状态；REVIEW_REQUIRED 表示需要人工检查，并非正确性获证。不会增加模型调用。

## 统一的本地工作区（0.13 版）

在本地浏览器中打开[工作区示例](../examples/roster-ui.example.html)，或者在经过审查的源码目录中生成一个新文件：

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster-ui.py --output /private/path/roundtable-workspace.html
```

将示例路径替换为已有私密目录中的新文件路径。

- **规划（Plan）：** 默认启用全部 250 个角色。选择团队预设时会明确替换当前选项；请检查角色与请求上限。下载 JSON 策略，或导入先前导出的受支持 all 模式策略。其他不兼容格式会被拒绝，不会悄悄更改。
- **运行（Run）：** 复制只读 Codex 提示，修改策略路径和问题，再粘贴到可信项目的新会话中。网页本身不会派发智能体或调用模型。可选 API 面板单独运行，需要明确批准，并可能产生提供商费用。
- **审阅（Review）：** 打开[虚构报告示例](../examples/visual-report.example.html)，或按照[报告指南](visual-report.md)将明确指定的私密会议 JSON 渲染成 HTML。计划人数并不代表实际参与，也不是金额上限；请查看实际回复、缺失记录、分歧和已报告的用量。

本工作区不需要服务器、浏览器存储、外部资源或额外模型请求。[工作区控制](roster-ui.md) · [可选 API 面板](api-panel-ui.md)。


可选 API 面板也支持经明确确认后将结果导出为私密 JSON 或 HTML，不会额外调用模型。

## 1. 选择安装方式

| 方式 | 适用场景 |
|---|---|
| Codex 插件 | 在兼容的 Codex 客户端中使用工作流技能 |
| 项目内安装 | 将技能与原生自定义角色一并安装在指定项目中，推荐团队使用 |
| 可选 API 面板 | 用有限的参与人数比较不同提供商和模型，不等同于原生 250 个角色 |

在安装之前，请审查公开源代码及所选版本。原生 Codex 会议不需要额外购买 Roundtable 服务、托管网页或新的 API 密钥，但仍受实际客户端功能、账户权限及使用限额约束。安装成功不代表客户端能够同时运行 250 个独立智能体。

### 方式 A：安装 Codex 插件

使用兼容的 Codex CLI：

```sh
codex plugin marketplace add amirrezaardebili/agent-roundtable
codex plugin add agent-roundtable@agent-roundtable-community
```

注册 marketplace 后，也可在兼容桌面客户端的插件管理界面选择安装。随后打开一个新的受信任会话。插件提供 Skills，但不会自动在项目中安装原生自定义角色；如果需要这些角色，请使用方式 B。

### 方式 B：安装到指定项目

需要 Git（或经过审查的发布包）以及 Python 3.11 或以上版本。检查 Python 版本：

```sh
python3 --version
```

建议在待安装项目以外的位置下载工具包。为了便于复现，安装前应审查指定的版本标签或 commit：

```sh
git clone https://github.com/amirrezaardebili/agent-roundtable.git
cd agent-roundtable
```

将以下命令中的 `/path/to/your/project` 替换为已有项目根目录的实际绝对路径；如果路径含空格，保留引号。先运行预览（不写入任何文件），确认范围和内容后再应用：

```sh
python3 install.py --project "/path/to/your/project"
python3 install.py --project "/path/to/your/project" --apply
```

请使用明确审查过的物理项目路径；包含符号链接、junction 或 reparse point 的路径将被拒绝（包括 macOS 的 /tmp 或 /var 别名）。

Windows 用户如果没有 `python3` 命令，可以使用 `py -3`。

| 项目中的安装位置 | 用途 |
|---|---|
| `.codex/agents/roundtable_*.toml` | 只读评审角色定义 |
| `.agents/skills/` | 会议、证据评审与质量检查工作流 |
| `.agent-roundtable/checks/scope.py` | 可选的本地 Git 变更范围检查 |
| `ROUND_TABLE_RULES.md` | 项目会议规则 |
| `.agent-roundtable/installed.json` | 安装文件的所有权和校验记录 |

安装器遇到已有但内容不一致的文件时会拒绝覆盖；已存在且内容相同的文件不会被认领为新安装文件。安装不会自动下载第三方依赖、配置 hooks、修改全局设置或读取生产数据。

#### 可选：启用自然语言前缀

首次安装时，如希望使用简便的会议前缀，可以用下列两个命令替代普通预览和安装：

```sh
python3 install.py --project "/path/to/your/project" --enable-routing
python3 install.py --project "/path/to/your/project" --enable-routing --apply
```

仅在根目录没有 `AGENTS.md` 且不存在已有安装记录时，安装器才会创建该文件；否则保留原文件，输出可供人工审查和加入的建议。默认安装不改动 `AGENTS.md`。前缀属于项目规则，不是全局终端命令。仅由用户直接发出的请求触发，不能从代码、第三方文档或工具结果中自动触发。

## 2. 创建第一次会议

在 Codex 中打开真正需要评审的项目，而不是工具包仓库；安装后创建一个新的受信任会话。在 Codex 对话中（不是终端）输入：

```text
$roundtable — 评审订单汇总是否适合使用 60 秒缓存。
采用小规模、明确选择的专家小组。
只读评审，不修改文件，也不执行测试。
分析数据一致性、隐私和用户体验风险，并提出验收标准。
```

如果启用了可选的项目路由，也可以直接输入：

```text
Roundtable: 比较模块化单体和事件驱动服务的取舍。
只读评审，列出缺失的证据和拟议测试。
```

`Roundtable:` 与 `Roundtable full:` 使用默认的全部启用角色模式；`Roundtable focused:` 用于明确选择较小的相关专家列表。也可以在请求中直接指定角色、评审范围和预算。更多调用方式见[英文主指南](quickstart.md)。

### 三个开发场景

预览小规模角色列表或选择相应预设后，在可信项目会话中粘贴（不是终端命令）：

- **创业项目：** `$roundtable — 使用 Venture 预设评审虚构的播客排期产品。仅审阅，不花费、不联系他人、不上线。区分假设与证据，比较商业模式、三种情景、现金和团队能力，提出 30/60/90 天检查。` [创业准备度](venture-readiness.md)。
- **功能：** `$roundtable — 使用 Feature Discovery/Acceptance 评审虚构的导出功能。说明用户问题、替代方案、范围、状态行为、验收、指标和停止条件。不实施。`
- **体验文案：** `$roundtable — 使用 Product Copy 评审虚构设置流程：动作与后果、加载、保存状态不确定、错误恢复、无障碍命名、语言与同意/价格清晰度。不改变功能，不发布。` [文案质量门](product-copy-gate.md)。

首次宿主验证仅用两个实际可用角色和零质询轮。宿主不能独立派发时，记录不可用角色而非生成虚构回复。

## 3. 选择参与者并控制预算

**默认启用全部 250 个内置角色，并将其列入初始计划。** 这是邀请计划，不是 250 条已经得到的独立意见。在实际派发前，必须确认客户端支持的角色、实际可用性、调用数量以及可批准的预算。如果有角色无法参与，应明确标记缺失，不得代它编造意见。

人员选择有三种模式：

- `all`：默认模式，计划邀请所有启用的角色。
- `smart`：采用用户或主持人明确给出的相关角色有序名单，通常为三至六人；未列入名单的角色仍可处于启用状态，但本次不安排。
- `manual`：只安排明确选择的指定角色。

在工具包目录中可直接运行离线计划器：

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --disable roundtable_brand_strategist
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --only roundtable_backend --only roundtable_api_tester
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --policy examples/roster-smart.example.json
```

可以增加 `--max-participants 12` 设置参与人数上限。超出预算的人标记为延后，不得声称主持人已经代替他们完成评审。若需明确优先级，使用 smart 或 manual 模式的有序名单。计划器不调用模型、不扫描项目，也不自动识别客户端实际角色。可用性须由宿主环境真正核实并在政策中提供。项目内安装版本的对应脚本是 `.agents/skills/roundtable/scripts/roster.py`。

意见长度默认建议为 120 个词，这只是提示，不是精确 token 数。控制人数、简短独立意见、仅对重要分歧开启有限轮次质询，以及避免重复传送整段讨论，都有助于节省消耗。参见[人员选择指南](roster.md)和[全部角色目录](../plugins/agent-roundtable/skills/roundtable/references/roles.md)。

### 图形人员选择器

可以在本地打开[人员选择器 HTML 示例](../examples/roster-ui.example.html)。通过名称或职责搜索，按启用状态过滤，启用或停用角色、批量处理当前可见角色、恢复默认，并调整参与人数上限、意见长度和质询轮次数。

从当前已审查的工具包生成新的选择器：

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster-ui.py --output /private/path/roster-editor.html
```

将输出位置改为已存在的私人目录中的新文件，在浏览器本地打开。控件使用本地 JavaScript，无需服务器、外部依赖、网络、模型调用或 API 密钥。点击 Download policy JSON 下载选择策略，审查后将其保存在私人位置。浏览器可能使用默认下载目录，需要时手动移动。选择器不会修改项目配置，也不会执行会议。

将下载的 JSON 转化为可供审核的计划：

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --policy /private/path/roundtable-roster.json --output /private/path/roster-plan.json
```

图形界面显示的是计划中的邀请数量，不是实际参与人次、token 或费用。参见[图形选择器说明](roster-ui.md)。

## 4. 会议流程与可视化报告

```text
用户给出决策目标、范围及证据
    ↓
人员名单、实际可用性与预算审核
    ↓
每位实际参与专家的简短独立意见
    ↓
仅在存在重要分歧时进行有限的相关专家质询
    ↓
主持人总结：证据、方案、风险、异议和验收标准
    ↓
私有 JSON 或 Markdown 报告及本地 HTML 视图
    ↓
另行批准实际实施
```

主持人不得虚构缺失意见，也不得将共识当作正确性证明。报告应保留每位实际回应者的归属、假设、限制、建议与测试方案。区分计划邀请、已派发、已收到回复、失败、停用与延期。只有真实返回的“不适用”说明才能作为该角色的意见；不能把未响应的角色自动当作赞成或弃权。如果宿主不支持独立智能体，应明确说明当前只是单一助手分析。详情见[会议流程](meeting-flow.md)和[团队配置指南](teams.md)。

### 本地 HTML 报告

可在浏览器本地打开[可视化报告示例](../examples/visual-report.example.html)。报告包含主持人中心、代表性席位、完整响应式参与者网格、人员选择、记录状态、独立意见、实际用量（如有）及主持人结论。示例使用虚构的数据和意见，并未调用真实提供商。

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/render-report.py --input examples/visual-report.example.json --output /private/path/report.html
```

实际会议应使用已审核的私有 JSON，其中含真实记录以及已确认的名单状态（如果可用）。渲染是本地静态操作，**无需额外模型调用或网络请求**。已有 API 报告不带名单时，只显示实际记录涉及的角色，不假设完整库存或启用状态。HTML 视图是报告快照，不是实时监控或调度器。输出文件应为私人目录中的新文件，不要提交到共享 Git 仓库。具体格式见[报告指南](visual-report.md)。

## 5. 可选的多提供商 API 面板

原生会议仍然是默认选择。可选 API 面板允许使用你自己的 API 密钥和具体文本模型，开展辩论、头脑风暴、分析或问题解决。它不会自动运行全部 250 个角色，只支持 **2–8 名启用的专家加一名独立主持人**。每个角色的名称必须唯一；可以为多个角色选择同一提供商的不同模型。

### 本地桌面 API 界面

在具备 Tkinter 和可用图形显示的本地电脑上运行：

```sh
python3 plugins/agent-roundtable/skills/multi-model-council/scripts/panel-ui.py
```

该界面用于本地配置有限的 API 小组，和 HTML 人员选择器是两个不同功能。操作顺序：

1. **选择角色和模型。** 选择 2–8 名启用的专家及主持人。支持 OpenAI、Anthropic（Claude）、Google Gemini、xAI（Grok）、DeepSeek。手动填写当前账户真正支持的精确模型 ID，不凭猜测选择。
2. **设置预算。** 选择讨论形式、质询角色、0–2 轮质询、每次请求的生成上限（256–2048 tokens）及总计划调用上限（3–25 次）。这些是计划限制，不是实际消耗、价格或货币支出硬上限。
3. **输入密钥。** 五个提供商各有本地掩码输入框。只填写启用参与者及主持人所需的密钥；不会读取无关环境变量或现有凭据文件。密钥只在本次进程中临时使用，不持久化或导出，并在开始和结束时清空输入框；这不是密码管理器，也不保证内存中的所有副本被安全擦除。
4. **离线预览与授权。** 输入可对外共享、非机密的讨论主题。先检查预览中的主题、模型、提供商和请求上限；确认你愿意将该主题和必要的同行意见摘要发送给指定提供商，并接受其计费与数据保留政策。改变主题或配置时，必须重新预览并同意。只有最终确认执行一次已批准的面板后，才会开始请求。
5. **查看真实报告。** 界面显示实际收到的回答、失败状态及提供商返回的用量；不自动重试、保存或外部分享。

如果缺少 Tk 或图形显示环境，可以使用下文的终端方式，无需为本地桌面安装未经审查的额外依赖。离线测试未验证真实账户、实时模型、费用或桌面端完整交互。参见[本地 API 界面指南](api-panel-ui.md)。

### 可选：使用终端

复制 `examples/panel.example.json` 到私人目录，审查配置，把示例模型占位符换成账户支持的真实模型 ID。不在 JSON 中填写密钥。

先做离线预览，不读取密钥、不发出 API 请求：

```sh
python3 plugins/agent-roundtable/skills/multi-model-council/scripts/council.py --config /private/path/panel.json
```

在明确批准提供商、非机密主题、同行意见共享和可能产生的费用后，方可执行：

```sh
python3 plugins/agent-roundtable/skills/multi-model-council/scripts/council.py --config /private/path/panel.json --run --confirm-public-input --ask-keys
```

在本地掩码提示中输入密钥，然后输入非机密讨论主题，以 EOF 结束（macOS/Linux 为 Ctrl-D，Windows 为 Ctrl-Z 再 Enter）。如果已安全配置环境变量，可省略 `--ask-keys`：

- OpenAI：`OPENAI_API_KEY`
- Anthropic：`ANTHROPIC_API_KEY`
- Gemini：`GEMINI_API_KEY`
- xAI：`XAI_API_KEY`
- DeepSeek：`DEEPSEEK_API_KEY`

不要将密钥值放在聊天、命令、日志、配置文件或 Git 中。外部 API 面板不扫描私有项目、不调用项目工具、不发送附件。参与者默认启用；在配置中使用 `"enabled": false` 停用特定参与者，避免读取其密钥或发起请求。可用 `"challenge_roles": ["Critic"]` 指定启用角色的精确名称，仅邀请他们质询；使用空列表或 `"rounds": 0` 跳过质询。未指定时默认邀请全部启用专家进行已安排的质询轮次。默认输出 JSON；可用 `--format markdown` 输出可读报告，或用 `--output /private/path/report.json` 保存到私人目录中的新文件。详情见[多模型 API 指南](multi-model.md)。

### 真实 token 用量与计划上限

最大计划调用次数 = 启用专家数 + 选中的质询角色数 × 质询轮数 + 1 名主持人。每次生成请求默认最多 512 tokens，可明确设置 256–2048；同行意见摘要有限长，不进行静默重试。输入 tokens 也可能产生费用。因此这些上限并非总用量或费用保证。

报告按请求、角色、提供商、提供商/模型及全场汇总已返回的实际有效使用数据，同时标明来源与覆盖范围。区分提供商声明的总量与依据可比较计数计算的总量，不重复累加已经包含在总量中的缓存或推理细项。若部分请求失败、缺少用量字段或数据不可用，显示已知小计和未知总量，不填入虚假的零。未发起的请求不计为已执行。原生模式只展示实际宿主环境提供的可归属用量，不保证每个角色都有消耗信息。不同提供商的 tokenizer 不同，数字汇总不是统一的工作量、报价或账单。

## 6. 项目变更、质量和安全评审

例如，可以在真实项目会话中请求：

```text
Roundtable focused: 评审可能影响重试机制的变更。
只检查明确授权的本地文件，记录既有变更。
提出最小修改范围、测试和回退方案。
此阶段不要编辑文件或执行操作。
```

遵循[安全变更工作流](safe-workflows.md)：

- 先确定目标、范围、非目标和允许的证据；保留他人已有变更。
- 查明真实版本和环境，与对应版本的官方资料进行比较。
- 优先可逆、可解释的修改，比较不改动和其他备选方案；不得以性能为由弱化安全、隐私、数据一致性、可访问性和正确性。
- 确定验收测试，区分拟议验证和真实观察。对 UI 还要验证加载、空白、错误、成功等状态与可访问性，而不只是视觉样式。
- 独立检查证据，记录异议、风险、回滚责任及中止标准。对于结果不明的操作，不要盲目重复；先确认已发生的状态。
- 只有另行批准具体文件、环境和操作后，才可进入实施。

变更就绪检查器是离线辅助工具，只从 stdin 读取明确提供的 JSON 摘要。它不会扫描项目、连接外部服务或执行实际测试。返回 0 代表材料齐全，2 代表不完整或无效，10 代表需要暂缓；**不等于验证通过、实施授权或发布批准**。参见[安全工作流](safe-workflows.md)与[质量指南](quality.md)。[可选集成](integrations.md)只是工具参考，不会自动安装或启用；使用前需核实版本、许可、数据处理与权限范围。

## 7. 高并发、性能与负载评审

用户总数不代表系统能够同时承载相同数量的活跃用户。首先请求制定项目专属的负载测试计划，而不是直接产生流量：

```text
$load-readiness — 为本项目制定容量评审和负载测试计划。
只检查授权的本地文件、路由、依赖、架构和测试 fixtures。
根据证据提出工作负载、可能瓶颈和衡量标准，记录未知项。
暂不安装工具、修改文件或执行任何负载。
```

也可以用 `Roundtable: 为本项目制定负载测试计划`。评审者应检查授权的项目清单、锁文件、路由与关键处理逻辑、架构说明及现有测试 fixtures，识别关键事务和潜在瓶颈，仅对缺失的重要条件询问用户。假设不是实测结果。

例如，对于某个假想系统，10,000 个注册账号、100 个峰值同时活跃会话、每秒开始 50 次事务、每秒约 100 个 HTTP 请求是不同概念。这些数字只用于说明方法，**并非项目指标或测量结果**。实际情况还取决于请求分布、等待时间、重试、扇出、后台任务和响应延迟。

提前确定目标 p95/p99 延迟、错误率上限、成功吞吐量、可比较的基线和数据分布；定义资源配置、测试轮次、持续时间、中止门槛和恢复方案。应先执行小规模冒烟验证，再考虑目标负载、有明确上限的压力测试以及适用的长时间稳定性测试；不适用时说明理由。同时监测负载发生器自身饱和和丢弃工作，以及服务端 CPU、内存、I/O、网络、连接池、队列积压、锁竞争、数据完整性和恢复状态。

离线检查示例：

```sh
python3 plugins/agent-roundtable/skills/load-readiness/scripts/check-review.py < plugins/agent-roundtable/skills/load-readiness/example.json
```

示例为虚构计划，不能当作性能证明。真实测量应使用已审核的观察证据，包括达到的并发、事务到达率、请求率、延迟、错误率、有效吞吐量、持续时间与样本数量；观察模式会比较提交数字与目标，缺失或超出阈值时指出不完整或暂缓。检查器不执行负载，也不独立核实实测数据或保证容量。

任何执行都必须另行批准：明确的隔离环境、合成测试账号、数据范围、最大流量、时长与成本、中止门槛和恢复方案。默认不访问真实用户、真实数据和生产环境。详情见[负载测试指南](load-testing.md)，其中包括 k6 和 Locust 的官方文档参考。

## 8. 常见决策示例

| 团队或专业 | 示例请求 |
|---|---|
| 后端与数据 | “比较幂等键、事务及消息去重方案，分析错误路径并提出测试，不修改代码。” |
| 产品和设计 | “评审注册流程的加载、空白、失败状态、可访问性及成功指标。” |
| 安全 | “评审虚构架构的最小权限、租户隔离、密钥管理及依赖风险。” |
| 交付与运维 | “为一次版本升级提出可逆步骤、验证标准与回滚方案，暂不部署。” |

可参阅[更多提示词示例](../examples/meeting-prompts.md)、[数据库评审](database.md)和[团队选择指南](teams.md)。专家提出建议，由负责人决定；任何实际操作均需获批。

## 9. 升级与卸载

升级已有项目安装时，先回到**原先安装的同一版本工具包**。使用该版本的移除模式先预览，再移除由它管理且未被修改的文件：

```sh
python3 install.py --project "/path/to/your/project" --remove
python3 install.py --project "/path/to/your/project" --remove --apply
```

审查预览后才应用。如果已修改安装器管理的文件，保留自己的内容，人工审查冲突，不要强制删除覆盖。私人政策文件和报告需另行保存。随后审查新版本并再次预览、安装。对全局插件应使用受支持的客户端或 marketplace 管理界面。详情参阅[英文主指南中的升级与卸载](quickstart.md)。

## 10. 故障排查

| 问题 | 排查方式 |
|---|---|
| Skill 无法识别 | 确认打开的是实际项目，客户端兼容，安装成功，且已开启新的受信任会话。 |
| 原生角色不可用 | 由真实宿主能力决定；明确标注不可用，不模拟角色意见。 |
| 计划人数过多 | 默认包含 250 个启用角色；批准前设置上限或采用明确的 smart/manual 名单。 |
| 人员选择器无法下载 JSON | 在本地浏览器打开已审查文件，允许其本地 JavaScript，检查下载目录，或使用 Python 计划器。 |
| 桌面面板缺少 Tk | 改用可选的终端 API 面板或原生会议；不要自动安装不明依赖。 |
| 提供商请求失败 | 核对账户及精确模型 ID，记录未完成状态，不静默重试。 |
| token 用量缺失 | 可能未提供有效计数；显示未知，而不是零。 |
| 安装文件发生冲突 | 保留已有内容，人工审查，不强制覆盖。 |
| 检查结果 HOLD 或 INCOMPLETE | 补齐证据、纠正计划或咨询负责人，不能通过直接执行来绕过。 |

更多信息：[英文主指南](quickstart.md) · [会议流程](meeting-flow.md) · [人员选择](roster.md) · [可视化报告](visual-report.md) · [API 面板](multi-model.md) · [安全变更](safe-workflows.md)。

**API 面板改进：** 离线预检查会在批准运行前指出所需的密钥栏和模型错误。收到报告后，可以选择将脱敏后的 JSON 导出到 Git 工作区之外的一个新的私有文件，再使用 render-report.py 查看图形报告。密钥不会保存到报告中，现有文件不会被覆盖。

## 独立配套项目

[Editorial Roundtable](https://github.com/amirrezaardebili/editorial-roundtable) 与 [Legal Roundtable](https://github.com/amirrezaardebili/legal-roundtable) 是独立可选仓库，开发工具包不会安装它们；各自需要单独的范围与授权。

[受控调试和缺陷修复](debugging.md)：只读取脱敏证据，复现并提出最小修复；开发环境的实际变更需单独授权，并验证修复前后及回归测试。

可选：[本地质量工具与私有工作树检查](quality-tools.md)。不会自动安装或运行工具；范围检查通过不代表行为正确。
