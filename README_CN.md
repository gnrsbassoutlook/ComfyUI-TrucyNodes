# 🎬 ComfyUI-TrucyNodes (翠西节点包)
**专为 AI 影视工业化、分镜创作、逻辑循环、生产力与 LLM 提示词驱动设计的终极套件**

---

## 📖 简介
TrucyNodes 是一套为 AI 影视工作流量身定制的专业节点包。它打通了从剧本资产读取（Excel/TXT/DOCX）、按索引加载素材（图/音/视频）、高阶逻辑循环（For-Loop）到后期视频合成的全流程；并通过 **LLM Loader Trucy**（三种大脑装载器）→ **Skill Runner Trucy**（skill 执行器）/ **VLM Runner Trucy**（图文推理）与 **ref2v Trucy**（MiniMax H3 参考生视频）等模块，把「本地大模型出提示词 → 参考素材编码 → 采样出片」整条链收进一个节点包。它强调“导演思维”，通过精准的参数控制和算力优化，让 AI 创作从“抽卡”进化为“生产”。

**[🇺🇸 English Version](./README.md)**

---

### [2026-12-02·晚] 任务菜单统一小写裸值 + MOSS 移出素材节点 + 示例工作流补齐

🧭 **严格归类：四个家族各有哪些任务**（这张表是唯一事实来源，菜单只是它的入口）

| 家族（技能预设） | 官方 Skill | 官方能力（严格分类） | 下拉项 | 挂在哪个节点 |
|---|---|---|---|---|
| **H3 Video** `H3（MiniMax 视频提示词）` | `h3-prompt-writing` | 文生视频 `t2va`；**i2v**：`i2va` 首帧 / `fl2va` 首尾帧 / `l2va` 尾帧；**ref2v**：`ref2va` 全参考 | `t2va` `i2va` `fl2va` `l2va` `ref2va` | `t2va` 在 **Prompt (T2V/T2I)**；其余四个在 **Prompt (Ref2V/I2I)** |
| **Qwen-Image 2.1** | `qwen-image-2-1-prompter` | 文生图 `t2i`；**i2i**：`i2i`（含多图参考） | `t2i` `i2i` | `t2i` 在 **Prompt (T2V/T2I)**；`i2i` 在 **Prompt (Ref2V/I2I)** |
| **H3-Image** | `h3-image-prompt-writing` | 文生图 `t2i`；**i2i**：`i2i`（含多图参考） | `t2i` `i2i` | 同上 |
| **MOSS-Image** | `moss-image-prompt-enhancer` | 出图提示词 `caption` / 像素版面 `layout`；**无 i2i** | `t2i`（别名）`caption` `layout` | 全在 **Prompt (T2V/T2I)**；**素材节点不出现** |

⚠️ **i2i / i2v / ref2v 是三个不同的东西，别混**

*   **i2i（图片编辑）= 输入图是「要改的素材」，不是某一帧。** 单图改图和多图参考合成**都是同一件事** —— 多图参考只是 i2i 的一种用法，不是另一类任务。所以菜单里只有一个 `i2i`：接 1 张就是普通改图，接 2~9 张就是多图参考编辑。Qwen 用 `<imageN>` 标记、H3-Image 用 `<Picture N>`，两边都支持多图（官方上限 16 张，本插件 9 槽）。
*   **i2v（图生视频）= 输入图是成片的「某一帧」。** `i2va` 当第一帧往前推、`fl2va` 首尾两帧夹住中间过程、`l2va` 当最后一帧倒推开局。图在时间轴上有确定位置。
*   **ref2v（全参考生视频）= 输入图/音频是「主体、风格、道具、场景的定义」，不是任何一帧。** `ref2va` 走完全不同的六段式（`subject_definitions` → `summary` → `retention_analysis` → `detailed_description` → `overall_soundscape` → `non_diegetic_music`），写的是"这些参考元素在片子里以什么形态出现、保留到什么程度"，跟 i2v 的"从这一帧动到那一帧"不是一回事。
*   一句话记：**i2i 改图、i2v 定帧、ref2v 定角**。

📌 **四处菜单约定**
*   **一律小写裸值**：`i2va` 不再写成 `H3·I2VA`，`i2i` 不再写成 `QWI·Edit` / `H3I·Edit`。家族由上面的「技能预设」决定，节点内按预设认领，不属于本家族就明说一句并退回 `auto`。
*   **`t2i` 与 `i2i` 都是共用项**：同一个 `t2i` 服务 Qwen / H3-Image / MOSS，同一个 `i2i` 服务 Qwen / H3-Image——按预设自动分派，不用来回换节点。
*   **MOSS 的 `t2i` 是别名**：官方只有 caption / layout 两种交付物，`t2i` 落到 `caption`（散文式出图提示词），预加载的附录也按 caption 走（不加载 layout 的坐标规则）。
*   **MOSS 不出现在素材节点**：官方 MOSS-Image 只有 caption / layout 两种**文生图**交付物，没有 i2i 图片编辑能力，放在 `Prompt (Ref2V/I2I)` 的预设下拉里只会误导。MOSS 三个入口（`t2i` / `caption` / `layout`）全在 **Prompt (T2V/T2I)**。等 MOSS 团队放出 Edit 能力，把 `素材预设选项` 那行过滤去掉即可恢复。
*   **历史图里的老值照常能跑**（`H3·I2VA` / `QWI·Edit` / `H3I·T2I` / `T2I` / `Caption`）：节点先剥前缀、再大小写归一，`Edit` 自动认成 `i2i`；只是下拉里选不到了。

🧪 **示例工作流补到 6 份**（`workflow/`）：`01_H3_prompt`（t2va）、`02_QWI_T2I_prompt`、`03_MOSS_caption_prompt`、`04_H3Image_T2I_prompt`、`05_MOSS_T2I_prompt`（别名）、`06_H3Image_i2i`（带 LoadImage，预设换成 Qwen 即 QWI i2i）。

### [2026-12-02] 新增 H3-Image 家族：MiniMax 官方图像提示词（H3 视频原样保留）
🖼️ **第四家族 `H3-Image（MiniMax 图像提示词）`**——MiniMax 官方仓库 `MiniMax-AI/MiniMax-H3-Image` 的 `skills/h3-image-prompt-writing` 已内置到 `skills/`（`SKILL.md` + `references/t2i-en.txt` + `references/edit-en.txt`）。任务两个：**T2I**（`Prompt (T2V/T2I)`，文生图）与 **Edit**（`Prompt (Ref2V/I2I)`，i2i 图片编辑，单图/多图都算，`<Picture N>` 按供给顺序引用）。
🧱 **H3 视频一个字没动**——`H3（MiniMax 视频提示词）`、`h3-prompt-writing`、`base-en.txt` / `ref-en.txt`、六段式与时间码全部原样；H3-Image 是另一套规范（英文整图描述 + 宽高比），两者只在 `<Picture N>` 标签上共用。老工作流存的预设值与任务值照常命中。
📐 **输出契约与 QWI 同款**：首行 `宽高比：W:H` → 空行 → `===== PROMPT =====` → 正文。模型照官方原生格式吐 ```text 围栏 + `Aspect ratio: 3:4` 时，节点自动确定性改写成该契约（幂等）。
🛡️ **新增 H3-Image 质量检查（零打断）**：首行/分隔行缺失、比例越界（超 1:3~3:1）、比例混进正文、空话质量词、Edit 分段、多图缺 `<Picture N>`、用户引号文字丢失——只记日志，输出照常流向下游。
🔎 **Auto 自己判断**：有参考图 → Edit（预加载 `edit-en.txt`）；无图 → T2I（预加载 `t2i-en.txt`）。附录只注入对应那本，不双份。`h3-image*` 前缀的自家/第三方 Skill 可直接挂，跨家族会忽略并回退内置。

### [2026-10-29] 提示词节点按「要不要吃素材」一分为二 + Skill Loader 可直接挑文件
✂️ **一个节点拆成两个，各有各的下拉**——原来那个 `Prompt (H3/QWI)` 一个下拉塞了 10 项（三家族的六种输入形态混在一起），纯文生图时下面还挂着 9 个图槽 3 个音槽的空位。现在按输入形态分开：
*   **`Prompt (T2V/T2I)`**：零媒体槽，任务下拉 `auto / t2va / t2i / caption / layout`。纯文生视频、纯文生图（Qwen / H3-Image / MOSS）、MOSS 长描述与版面全在这儿。
*   **`Prompt (Ref2V/I2I)`**：9 图 + 3 音槽位不变，任务下拉 `auto / i2va / fl2va / l2va / ref2va / i2i`。首帧、首尾帧、尾帧、全参考、图生图（i2i）都在这儿。
*   **任务值是裸值，家族由预设决定**：`t2i` 一项同时服务 Qwen / H3-Image / MOSS，`i2i` 一项同时服务 Qwen / H3-Image。历史图里存的老写法（`H3·T2VA` / `QWI·Edit`）直接跑仍然正常，只是下拉里选不到了。
🧩 **Skill Loader 上多了个「选择 .md 文件」按钮**——原来那两个要你手动往里粘正文的输入框（加载文件名 / 加载文件内容）已藏起来，换成一个按钮：点开挑本地文件，`.md` / `.txt` 都认，**支持多选**（第一个优先取 `SKILL.md` 当正文，其余以 `===== 文件名 =====` 分块追加，等于"正文 + references"一次带进来）。选完自动切到「自动选择」，状态行写明加载了哪份、带几份附录；「清除」退回内置。纯前端读取，文件不出本机。
🎯 **跨家族选错会明说**：新节点不带家族前缀，选了跟当前预设不匹配的任务（比如 QWI 预设下选 `T2VA`）会记一行「任务 X 不属于 Y 家族，改用 Auto」，而不是闷着跑。

### [2026-10-27] 提示词节点新增 MOSS-Image 家族：官方 Prompt Enhancer 预设
🎨 **MOSS-Image（提示词增强）预设**——`🚀 Skill Runner Trucy · Prompt` 的技能预设从两家族扩到三家族，新增 MOSS 官方 `moss-image-prompt-enhancer`（内置 `skills/moss-image-prompt-enhancer/`）。任务下拉出现 **MOSS·Caption / MOSS·Layout**（现归 `Prompt (T2V/T2I)` 节点）：
*   **Caption**：把一句创意扩写成长描述散文（主体/动作/环境/镜头/光线/材质/色调），可直接生图，不带任何字段包装。
*   **Layout**：像素级版面控制（类似 Ideogram 那类"指定哪块放什么"的能力）——画布宽高 16 的倍数 + 扁平 `items` + 绝对像素 bbox，用于海报、多面板、精确文字排版。
📐 **坐标由模型自己算，不用你手算**——官方 Skill 原本是"写 draft.json → 跑 compile_prompt.py"，节点里没有 shell，所以这套换算已内化进 Skill 与 references：`v1=floor(y1)−H//2`、`v2=floor(x1)−W//2`、`v3=ceil(y2)−H//2`、`v4=ceil(x2)−W//2`，输出顺序 `y,x,y,x`，负值表示位于中心左上（正常，禁止钳零）。Layout 输出第一行给 `尺寸：WxH`（生成参数，不进提示词），分隔行后只放一行紧凑 JSON。
🛡️ **新增 MOSS 质量检查（零打断）**——框越界、顺序写反（yxyx→xyxy）、忘做中心化、画布非 16 倍数、JSON 多带非法字段、Caption 误输出 JSON，一律只记日志并照常流向下游。
⚙️ **老工作流零影响**——预设与任务都是新增枚举值，原有 `H3（…）`/`Qwen-Image-2.1（…）` 选项原封不动；跨家族任务选错会自动纠正为 Auto 并记日志。

### [2026-10-17] 执行节点大清整：VLM 通用标签 + 采样微调 + llama.cpp 提速控件
🏷️ **VLM Runner 标签改通用口径**——接入的图片在节点内部按 **图片1…图片8** 指代、视频按 **视频1** 指代，提示词要求模型分别描述每张图片。该节点的 H3/QWI 标签下拉已删除（它压根不进 Skill 家族工作流）；Chat / Prompt 的 Skill 家族标签逻辑保留不动。
🛡️ **媒体输入空值不崩全覆盖**——8 个图槽 + 1 个视频口，空置 / 上游被静音 / 零尺寸 / 坏路径 / 认不出的对象一律跳过记日志（视频模式下无可用的东西时报设计内的清晰错误），绝不抛原始异常、绝不发空提示词。
🎚️ **三个执行节点新增采样微调**（Chat / Prompt / VLM Runner）：`top_p` / `top_k` / `重复惩罚` / `seed` / `保留思考过程`——每项默认「不指定、不发」，老工作零行为变化。`top_p`/`seed` 是 OpenAI 标准请求字段（本地 + LM Studio + 远程都生效）；`top_k`/`重复惩罚` 是 llama.cpp 专有字段（本地 + LM Studio 生效，严格 API 没有，被拒自动去掉重试）。
⚡ **LLM Loader 新增 llama.cpp 提速控件**（参考社区最快的 llama-TE，仅本地 GGUF 生效）：KV 缓存 K/V 量化（`q8_0` 等，默认「不指定」= 原生 f16 不动）+ Flash Attention 三态开关（默认「不开启」= 不碰 llama.cpp 默认）。
🧹 Chat / Prompt 的旧版通用「图片」端口已删除（9 个编号图槽全覆盖，老工作流里连它的线需改一次）。

### [2026-10-16] 「大脑与参考」更新：LLM Loader + Skill Runner + VLM Runner + MiniMax H3 ref2v
🧠 **LLM Loader Trucy**（自 ComfyUI-TrucyLLM 合并）：大脑装载器——一个节点三种大脑（局域网LM Studio / 远程API / 本地GGUF）。它只装载大脑、本身不执行任何 Skill；**LLM** 输出端口同时喂给 **Skill Runner Trucy** 家族与 **VLM Runner Trucy** 节点。
🛠️ **Skill Runner Trucy**：真正的 skill 执行器家族——Skill Loader → Chat / Prompt (H3·QWI) → 卸载模型，附带 API预设地址簿与零打断质量层。
👁️ **VLM Runner Trucy**：无 skill 机制的图文推理——**最多 8 张图片或 1 个视频，图文互斥**。本地 GGUF 大脑直接收**视频文件本体**（Qwen-VL 经 llama.cpp mtmd + ffmpeg 原生读视频，带时间戳）；远程大脑 / 缺 ffmpeg / 原生发送失败时**自动退化为等距抽帧**。设计上**没有文本模式**——纯文本对话是 Chat 节点的活。
🎬 **ref2v Trucy**：MiniMax H3 Ref2VA 参考编码双形态——缓存层双节点（参考编码刻意不接提示词，只改提示词时蹭 ComfyUI 内置缓存跳过 VAE 重编码）+ 合并版单节点（提示词必失效，改节点内 LRU 自管缓存）。
🧹 清理：移除早已废弃的 Klein 编码节点与两个过时的 H3 预处理/提示词节点；README 按实际在册节点全量重写。

### [2026-07-03] 工业级生产管线整合：性能与稳定性里程碑
🎬 智能代理视频加载器 (TrucyVideoLoaderIndex)：新增专业级“代理媒体”流程。
降维打击：引入 FPS 抽帧（支持 4/8/12 关键帧抽样）与分辨率代理缩放（支持 128p-1280p），大幅降低视频输入对显存的冲击，完美适应 AI 推理负载。
智能冗余保护：加入索引越界防御——当索引超出范围时自动生成 1kHz 提示音，确保工作流永不中断。
🚀 增强版 LTX MSR 视频预处理：新增背景图智能识别逻辑，可自由选择任一 img 插槽作为空间锚点（Base Target），不仅适配 41 帧标准，同时兼容多种帧数分布，不再被原作者的硬编码所束缚。
🛠️ 生产级鲁棒性：所有桥接与逻辑节点全线集成 ExecutionBlocker 机制。现已实现下游节点的网页级 Mute/Bypass 主动干预，调试阶段彻底告别卡顿与报错。
🏗️ 架构大一统：完成了 Trucy 命名空间的全量升级与 Matrix 遗留代码清理。全套代码已实现模块化物理隔离。

### [2026-06-26] 导演剪辑版更新：极致的流程控制与性能榨取
🛡️ 全新节点：Trucy 图像直通桥接器 (6路/10路)：专为复杂影视分镜工作流设计的“理线神器”与“流程路由器”。
零显存开销：采用指针传递，不对图像张量做任何多余操作，不占用 1 字节额外内存。
物理级算力阻断：保留 disable_out 开关。开启“禁用输出”时，节点会在底层抛出 ExecutionBlocker 信号。所有连接在此通道后方的 KSampler 或视频合成节点将被直接物理阻断（不再报错或计算假图像），极大节省调试期的算力和时间！
🔢 文字转数字节点优化 (Text To Number)：去除了强制连线 (forceInput) 限制。现在你可以直接在节点上手打输入文字，节点依然会智能地为你同步输出 String、Int 和 Float。
✨ 代码洁癖级梳理：持续精简 image_adapter.py，确保界面清爽、逻辑硬核。

## 🚀 核心模块详述

**共 53 个节点。** ComfyUI 菜单分类：`TrucyNodes/Logic`、`/Image`、`/Toolkit`、`/Text`、`/Excel`、`/Audio`、`/Video`、`/LLM Loader`、`/Skill Runner`、`/VLM Runner`、`/ref2v`，外加 `sampling/custom_sampling/samplers`（下面的 DMAD 采样器）。

### 1. 逻辑与流程控制 (Logic 系列)
*   **Trucy For Loop (Start / End, 9路 / 2路)**: 逻辑核心。
    *   9路版支持 **9路同步变量通道**（value1-value9）+ 1路 Flow + 1路 Index；2路版为轻量场景准备。
    *   强大的范围解析：支持 `1-3, 5, 10-12` 这种复杂序列，带索引模式与步进。
    *   高效递归：在 ComfyUI 内部实现真正的图扩展循环。
*   **Trucy Any Switch (6路/10路)**: 任意类型多路选择器——LATENT / IMAGE / AUDIO / STRING / INT / FLOAT 通吃，一个节点收束所有类型分歧。
*   **Trucy Control Bridge**: 布尔控制桥。disable_out 触发 ComfyUI 原生 ExecutionBlocker，下游节点被物理阻断（不产假图、不烧算力）。
*   **Trucy Remote Toggle 6x6**: 按节点 ID 远程成组 Mute/Bypass——填 A/B 两组 ID 清单即可批量开关，不用满画布找节点。
*   **🚀 5-way Mute/Bypass Nodes-Remote**: 一个 master 整数按取值把执行分流到五个节点组。
*   **Trucy Frame & Seconds Converter**: 帧 ↔ 秒换算，多种舍入模式，INT + FLOAT 双输出。

### 2. 图像管线 (Image 系列)
*   **Trucy Image Loader by Index / Image Loader (6路)**: 目录 + 索引加载，越界有兜底；6路版一次装入排序连续的 6 张图。
*   **🚀 字符加载器 (String 6/10)**: 直接输入 ID（如 "X1"）或文件名，支持智能模糊匹配；空槽位自动占位，资产管理不再痛苦。
*   **🚀 图像直通桥接器 (6路/10路)**: 指针传递、零显存开销；每通道独立 disable_out 物理阻断。
*   **Trucy Image Size Adapter**: “分辨率桥梁”。专为 **1088p 转 1080p** 无损居中裁切/拉伸设计。
*   **🚀 资产网格拼图 (6/10)**: 极低显存占用的资产缩略图网格，支持标签与空位占位图。
*   **🚀 Image Save (Trucy)**: 自定义路径 + **png / jpg / webp** + 质量/压缩级别，对标 LayerStyle 的 SaveImagePlus 但补上了「同名怎么办」。**同名处理**一栏可切：`覆盖同名`（固定写 `_00001`，反复跑覆盖同一个文件，适合固定输出给下游读取）/ `自动递增`（默认，接在目录里最大编号往后排，绝不覆盖）。png 可把 prompt / workflow 嵌进元数据；路径不在 output 下时自动生成 temp 预览。多图 batch 一次输出多行路径。

### 3. 文本与数据工具箱 (Toolkit / Text 系列)
*   **🚀 文本拆分器 (6/10)**: 括号 + 分隔符拆分，或 **None (Direct Split)** 直拆模式。
*   **🚀 ID 提取器**: 从文本中“嗅探”ID（如 `X1`），支持搜索模式与剩余文本输出。
*   **🚀 字符切割刀 / 智能文本切割**: 文本手术刀。自定义左右符号，精确截取中间内容。
*   **🚀 文本符号嗅探器**: 从多槽位文本中提取符号与编号。
*   **🚀 文本清洗器**: 关键词移除 + 模糊清理，专治 LLM / Excel 的脏输出。
*   **🚀 文字转数字节点**: 手打输入文字，同步输出 String、Int、Float、Boolean。
*   **🚀 Doc-Loader-Trucy**: 绝对路径加载 TXT / MD / DOCX，编码自动识别。
*   **🚀 TXT Loader by Index**: 按索引批量读取 TXT 剧本，完美适配循环节点。
*   **🚀 Text Preview & Save**: 文本预览与智能保存。支持**自动编号递增**（防止覆盖）和**路径失效自动重定向**。自定义目录可直接粘贴 Windows 右键复制的带引号路径（`"D:\out"` 与 `D:\out` 等价）。**同名处理**一栏：`覆盖同名`（默认，旧版先归档到 `history_subfolder` 再覆盖主文件）/ `自动递增`（写成 `scene_note_00001.txt`，不归档、不覆盖）。
*   **🚀 Trucy Folder Iterator**: 按过滤模式遍历文件夹，把文件路径喂给下游。
*   **🚀 Trucy Dataset Saver**: 图像 + 文案配对存盘，数据集构建一条龙。

### 4. Excel 驱动分镜 (Excel 系列)
*   **TrucyExcelReader**: Excel 单格读取器。内置**智能数字提取**（正则逻辑），能从复杂的备注中抓取数值。
*   **TrucyExcelReader6 / TrucyExcelReader10**: 按行批量读 6/10 列——Excel 一行 = 循环里一个镜头。

### 5. 音视频合成 (Media 系列)
*   **TrucyAudioLoaderIndex**: 高效音频加载。支持 **自动重采样** (44.1k/48k) 和 **1kHz 提示音兜底**。
*   **🚀 Audio Detector & Padder**: 音频长度检测（秒/帧双输出）与补齐到目标长度。
*   **🚀 Empty Audio Generator**: 按秒或帧合成静音音频（conditioning 占位救星）。
*   **🚀 Save Audio**: 音频多格式落盘，支持重采样。目标目录同样可直接粘带引号的路径。**同名处理**：`自动递增`（默认，`Voice_00001.mp3`、`_00002`…）/ `覆盖同名`（固定 `_00001`，反复跑覆盖同一个文件）。
*   **TrucyVideoLoaderIndex**: 专业代理视频流程——FPS 抽帧、分辨率代理缩放、越界保护。
*   **TrucyVideoCombine**: FFmpeg 管道直通编码（注册在 VHS 分类下）。不产生垃圾文件，支持 MP4/WebP/GIF 及音频自动混流。**自定义存放路径支持带引号粘贴**（`"D:\ComfyUI-Output"` 会自动去掉引号）。**同名处理**：`覆盖同名`（默认，自定义路径里固定写 `前缀_00001.mp4`，反复跑覆盖同一个文件）/ `自动递增`（接在自定义目录最大编号后面，绝不覆盖）。视频输入不再用随机 uuid 命名，改为 `前缀_00001.mp4`，文件名可预期。

### 6. LLM Loader Trucy（大脑装载器）
装载三种大脑之一，从 **LLM** 端口输出。它本身不执行任何 Skill——同一个大脑既喂给 **Skill Runner Trucy** 家族（第 7 节），也喂给 **VLM Runner Trucy** 节点（第 8 节）。

*   **🚀 LLM Loader Trucy**：三种大脑一个下拉切换——
    *   **局域网LM Studio**（`http://<Mac-IP>:1234/v1`，默认 `gemma-4-e4b-it`）
    *   **远程API**：DeepSeek / OpenAI / 任何 OpenAI 兼容服务（`api_base` + `api_key` + `model`；只写域名如 `https://api.deepseek.com` 自动补 `/v1`）。**`model` 是必填自由文本框**——任意模型 ID 随手填，含中转站模型名（如 `gemini-3.1-flash-lite-preview`）；「API预设」选中只帮填、不锁死，之后随便改
    *   **本地GGUF**：本机显卡跑 `ComfyUI/models/LLM`（含子文件夹）下的 gguf，带 mmproj 视觉投影、`n_ctx` / `n_gpu_layers` / `n_batch` 与 Qwen3.8 系思考控制
    *   **本地专用提速控件（llama.cpp，参考社区最快的 llama-TE）**：「KV缓存K类型 / KV缓存V类型」（默认「不指定」= 不动 llama.cpp 原生 f16；`q8_0` 省显存，大模型+长上下文常常还更快）+「Flash Attention」三态开关（「不开启」= 不碰 llama.cpp 默认行为；「开启 / 关闭」= 显式覆盖）。**这两个是加载期参数，只对本地 GGUF 有意义**——LM Studio / 远程API 的等效调优请在各自界面设置

**API预设地址簿**：LLM 节点带「API预设」下拉 + 「＋ 保存为API预设」按钮，存于插件目录 `api_presets.json`（**本地明文含 Key，切勿外发整个插件目录**）。

### 7. Skill Runner Trucy（skill 执行器）
真正的 skill 执行器家族：**LLM Loader → Skill Loader → Chat / Prompt → 卸载模型**。

*   **🚀 Skill Loader Trucy**：扫描内置 `skills/`（及 `comfyUI-llama-TE/skills`，存在时自动兼容）；可固定选一个，也可交给大脑自动匹配。
*   **🚀 Skill Runner Trucy · Chat**：大脑 + Skill + 提示词 → 文本，带 **12 个参考素材槽位**（🖼️ 图1-9 / 🎵 音1-3）。空槽位跳过并记日志，绝不卡流水线。（旧版通用「图片」端口已删除——9 个编号图槽全覆盖，老工作流里连它的线需改一次。）
*   **🚀 Skill Runner Trucy · Prompt (T2V/T2I)**：**零媒体槽**的纯文本提示词节点——只有一个 LLM 口、一句话创意，任务下拉 `auto / t2va / t2i / caption / layout`。文生视频、文生图（Qwen / H3-Image / MOSS）、MOSS 的 caption 与 layout 都在这儿，**MOSS 预设只在这个节点出现**。节点里没有 9 图 3 音那些空槽位，宽度只有带素材版的一半。
*   **🚀 Skill Runner Trucy · Prompt (Ref2V/I2I)**：**带素材**的提示词节点——9 个参考图 + 3 个参考音频槽位，任务下拉 `auto / i2va / fl2va / l2va / ref2va / i2i`（**没有 MOSS**：MOSS 只有文生图，没有 i2i）。首帧、首尾帧、尾帧、全参考、i2i 图片编辑（Qwen 与 H3-Image 共用 `i2i`）都在这儿。
    两个节点共用同一套执行链、同一套质量层、同一套采样微调控件，差别只是「这次要不要吃素材」。**老节点类名与端口一个没动**，所以历史工作流不会红框；把纯文本任务从老节点挪到新节点，只是下拉变短，不是能力变化。
*   **🧩 第三方 Skill 可直接用**：把 GitHub 上拿到的 skill 目录整个丢进 `skills/`，刷新页面即出现在 `Skill Loader` 下拉，**不需要合并附录、不需要重启**。规则有三条：① 内置三家的 `references` 按任务精选加载，第三方则**全量自动兜底注入**（最多 6 份、单份 ≤24000 字符、合计 ≤48000 字符，超限跳过并记日志，绝不截断）；② 图像预设允许同家族 skill（`qwen-image*` / `moss*` 前缀），跨家族才回退内置；③ H3 预设不设限，任意 skill 都能挂。想临时试一份不落盘，用 Loader 的「加载文件内容」直接粘。
    **想试一份现成的？** `Skill Loader Trucy` 节点上有个 **「选择 .md 文件」按钮**（原来那两个塞正文的输入框已藏起来）——点一下就能从本地磁盘挑文件，`.md` / `.txt` 都认，**支持多选**：第一个（优先 `SKILL.md`）当正文，其余按 `===== 文件名 =====` 分块追加在后面，所以"SKILL.md + references/*.md"可以一次选进来。选完自动把下拉切到「自动选择」，状态行会写清加载了哪份、带几份附录；「清除」按钮退回内置 Skill。这条路只在本次会话生效，长期用还是放进 `skills/`。
    **纯文本同样能用**：9 个参考图 + 3 个参考音频槽位全部为 optional，`t2va` / `t2i` / `caption` 三类任务**不接任何素材**即可运行——一句话创意直接换成成品提示词。`workflow/` 目录备了 **6 份最小示例**（只有「LLM Loader → Prompt → 文本预览&保存」，不含 diffusion/CLIP/VAE）：`01_H3_prompt`（t2va）、`02_QWI_T2I_prompt`、`03_MOSS_caption_prompt`、`04_H3Image_T2I_prompt`、`05_MOSS_T2I_prompt`（别名）、`06_H3Image_i2i`（带一张 LoadImage）。拖进 ComfyUI 或从侧边栏 *Trucy Prompt* 分组打开即可。
*   **🚀 Skill Runner Trucy · Unload Model**：采样前释放本地 GGUF 显存；把「上游」通配输入接到提示词节点输出即可固定执行顺序。
*   **采样微调**（Chat / Prompt / VLM Runner 三个执行节点都有，每项默认 = 「不指定、不发」，老工作流零行为变化）：`top_p` / `seed` 是 OpenAI 标准请求字段（本地 GGUF / LM Studio / 远程API 都按请求生效）；`top_k` / `重复惩罚` 是 llama.cpp 专有字段（本地 GGUF 与 LM Studio 生效，严格 OpenAI 兼容 API 没有这俩字段——被 400 拒绝时自动去掉重试，不打断流水线）；`保留思考过程` 仅本地 GGUF 思考型模型生效。详见第 8 节。
*   **推理后自动卸载**（Chat / Prompt / VLM Runner 三个执行节点都有，默认关）：仅本地 GGUF 生效，本次推理完成后自动卸载模型释放显存（下次推理重新加载，略慢）。多个执行节点共用一个 LLM Loader 时建议只挂在最后一个上；也可以继续用专用的「卸载模型」节点。远程API / 局域网LM Studio 下无效（模型不在本机）。

### 8. VLM Runner Trucy（图像 / 视频推理）
纯**系统提示词 + 用户提示词 + 图片或视频 → 文本**——**不经过 Skill Loader**（与 Skill Runner 家族的唯一区别即此）。形态对标 `comfyUI-llama-TE` 的 `QwenTE图像推理`，并扩展了视频输入。

*   **🚀 VLM Runner Trucy**：LLM（三种大脑任意）+「输入模式」（**图片 / 视频——互斥，绝不并用**）+ 系统/用户提示词 → 文本：
    *   **图片模式**：🖼️ 参考图1-8。节点内部用**通用标签 图片1…图片8** 指代（本节点不进任何 Skill 家族工作流，H3/QWI 标签规范与它无关），并在提示词里要求模型**分别描述每张图片**。槽位号保留——空置/被静音/损坏的槽位跳过并记日志，绝不重排编号
    *   **视频模式**：🎬 一个视频（接 LoadVideo 输出），内部标签 **视频1**。本地 GGUF 大脑直接收**视频文件本体**——llama.cpp 的 mtmd 通过 ffmpeg 子进程解码（需 PATH 里有 `ffmpeg` + `ffprobe`，常见 ComfyUI 整合包都自带），Qwen-VL 以约 4 fps 原生读视频并带时间戳。远程大脑、缺 ffmpeg 或原生发送失败时**自动退化为等距抽帧**（「视频抽帧数」，默认 8）按图片发送——每帧保留时间戳，时间维度的分析在退化通道下依然成立
    *   两边都接了？由模式下拉决定发给大脑的内容，另一边忽略并记一行日志
*   **所有媒体输入都有空值不崩保护**：8 个图槽 + 1 个视频口，空置 / 上游被静音 / 零尺寸 / 坏路径 / 认不出的对象一律跳过并记日志（视频模式下无可用的东西时报设计内的清晰错误），绝不把原始异常抛上流水线，更绝不发空提示词
*   **设计上没有文本模式**——纯文本对话请用 Skill Runner 的 Chat 节点。某模式下什么都没接时报错说清楚，绝不发空提示词。
*   **采样微调**（三个执行节点同款，每项默认 = 「不指定、不发」，老工作流零行为变化）：
    *   `top_p` / `seed`——**OpenAI 标准请求字段**：本地 GGUF、LM Studio、远程API 都按请求生效
    *   `top_k` / `重复惩罚`——**llama.cpp 专有字段**：本地 GGUF 与 LM Studio 生效；严格 OpenAI 兼容 API 没有这俩字段（设了多被忽略；被 400 拒绝时节点自动去掉再重试一次，流水线不中断）
    *   `保留思考过程`——仅本地 GGUF 思考型模型：输出里保留 `<think>` 思考块（默认剥掉只留正式回答）。远程推理模型的思考由 API 单独返回，本开关无效
    *   远程大脑除 temperature / top_p 之外的等效调优，请在 LM Studio / API 提供方界面设置
*   **推理后自动卸载**（默认关）：仅本地 GGUF 生效，推理完成后自动卸载模型释放显存（下次推理重新加载，略慢）；远程大脑下无效。
*   **注意**：媒体能否真到模型取决于大脑——本地 GGUF 需选 mmproj 投影；DeepSeek API 现已支持图片（返回模型名为 `deepseek-flash`），视频模式走抽帧退化。

### 9. H3 ref2v Trucy（MiniMax H3 参考生视频）
官方 MiniMax H3 Ref2VA 管线的参考 conditioning，双形态任意选（参考编码数学逐位一致，单测对冲）：

*   **🚀 H3 ref2v Trucy · 参考编码（缓存层）**：参考图/音频 + 双 VAE → AV latent + ref_data。**刻意没有 prompt 输入**——只改提示词时 ComfyUI 内置缓存直接跳过 VAE 重编码。
*   **🚀 H3 ref2v Trucy · 提示词编码（出口）**：clip + prompt + 上游 ref_data → positive conditioning；提示词变动时只有它重跑。
*   **🚀 H3 ref2v Trucy · 参考转视频（合并版）**：单框形态，连线同官方 `MiniMaxH3ReferenceToVideo`；因含 prompt 缓存必失效，改**节点内 LRU 自管缓存**（每槽位内容 sha1 + VAE 实例身份 + 弱引用存活校验）。

两种形态都复用官方 helper（`_resize` / `_encode_ref_audio` / `_empty_av_latent`），遵循官方 `<Picture N>` / `<Audio N>` 标签规范（我们槽位 1 起编号 vs 官方 `ref_image_0` 0 起——端口名只是 kwargs 键，对结果零影响），全链路空值安全。视频参考端口已按决定摘除（确需时用官方 `MiniMaxH3ReferenceToVideo`，仍在册；收集后端休眠于 `trucy_media.py`）。

### 10. MOSS-Image Prompt Enhancer（提示词节点第三家族，内置 Skill）

MOSS 官方仓库 `OpenMOSS/MOSS-Image` 里的 `skills/moss-image-prompt-enhancer` 已原样内置到 `skills/`，对应 **`Prompt (T2V/T2I)`** 节点（零媒体槽那个）的预设 **`MOSS-Image（提示词增强）`**，任务下拉给三个：

*   **`t2i`（别名，最常用）**：官方只有 caption / layout 两种交付物，没有独立的 t2i；但「文生图」是它最常见的用法（实际上 90% 以上就只用这一档），所以 `t2i` 直接落到 `caption`（附录也按 caption 走，不加载 layout 的坐标规则）。
*   **`caption`**：一句粗糙创意 → 长描述散文（主体 / 动作 / 环境 / 镜头 / 光线 / 材质 / 色调），可直接喂任何生图模型，**不带任何字段包装**。
*   **`layout`**：像素级版面控制（类似 Ideogram 那类「指定哪块放什么」的本事）——画布宽高取 16 的倍数 + 扁平 `items` 数组 + 绝对像素框，用于海报、多面板、精确文字排版。

> **MOSS 只在 `Prompt (T2V/T2I)` 出现**：官方没有 i2i 图片编辑，所以 `Prompt (Ref2V/I2I)` 的预设下拉里**没有这一项**。等 MOSS 团队放出 Edit 能力，把 `trucy_skill_runner.py` 里 `素材预设选项` 的过滤条件去掉，它就会自动回到素材节点。

**输出契约（layout）**：第一行 `尺寸：WxH`（这是给生图端的参数，**不进提示词正文**）→ 空一行 → `===== PROMPT =====` → 分隔行后**只放一行紧凑 JSON**，根字段仅允许 `summary` / `items` / `bbox_coord_space` / `bbox_format`（后两者固定为 `abs_centralized` / `yxyx`）。

**坐标由模型自己算，不用你手算**：官方流程是「写 draft.json → 跑 compile_prompt.py」，但节点里没有 shell、也没有文件系统，所以把这套换算内化进了 Skill 与 `references/compile-rules.md`——`v1=floor(y1)−H//2`、`v2=floor(x1)−W//2`、`v3=ceil(y2)−H//2`、`v4=ceil(x2)−W//2`，输出顺序 `y1,x1,y2,x2`；**负值表示位于画面中心左上，属正常结果，严禁钳零**。

**质量层（零打断，与 H3/QWI 同一套开关）**：
*   忘做中心化——节点做**确定性补算**：若所有框都非负且都在画布内，判为「直接写了左上角像素」，自动减中心（幂等，重复运行不再动）；混用（已有负值）或越界时不猜、只报警。
*   只记日志不打断的问题：画布宽高非 16 倍数、缺「尺寸：」行、缺 `===== PROMPT =====`、JSON 不可解析、根字段非法或缺失、`bbox_coord_space` / `bbox_format` 写错、框越界或顺序写反（xyxy）、Caption 模式误输出 JSON、8K / masterpiece 一类空话质量词。

**怎么用**：
*   **纯文本即可跑**：零媒体槽，一句话创意就够；`workflow/03_MOSS_caption_prompt.json`（caption）与 `workflow/05_MOSS_T2I_prompt.json`（t2i 别名）是现成的最小图（只有 LLM Loader → Prompt → 文本预览&保存）。
*   **采样**：caption 温度 0.6~0.8 / max_tokens ≥2048；layout 0.4~0.6 / ≥4096（layout 是长 JSON，高温容易漏 `items` 或把 bbox 写歪，写歪了质量层会报）。
*   **同家族 Skill 可替换**：`moss*` 前缀的自家 / 第三方 Skill 能直接挂进 MOSS 预设；H3 风格或 `qwen-image*` 家族的 Skill 会被忽略并回退内置（跨家族只在日志里说一声）。
*   **MOSS 是纯文生图 Skill**，没有图片编辑任务，所以它不在素材节点的预设里；要改图请走 `Qwen-Image-2.1 · i2i` 或 `H3-Image · i2i`。

### 11. H3-Image Prompt Writing（提示词节点第四家族，内置 Skill）

MiniMax 官方仓库 `MiniMax-AI/MiniMax-H3-Image` 里的 `skills/h3-image-prompt-writing` 已内置到 `skills/`（`SKILL.md` + `references/t2i-en.txt` + `references/edit-en.txt`），对应预设 **`H3-Image（MiniMax 图像提示词）`**。

**和 H3 视频是两套独立规范，互不影响**：H3 视频仍然是 `H3（MiniMax 视频提示词）` + `h3-prompt-writing`（`base-en.txt` / `ref-en.txt`、六段式、时间码、音效），一个字没改；H3-Image 只走 `h3-image-prompt-writing`（`t2i-en.txt` / `edit-en.txt`、英文整图描述 + 宽高比）。两者共用 `<Picture N>` 标签规范。

任务两个：

*   **`i2i`**（在 `Prompt (Ref2V/I2I)` 节点，带参考图；官方最多 16 张，本插件 9 个槽）：先用 `<Picture N>` 按供给顺序给每张图定义角色（主体 / 身份 / 属性 / 构图 / 文字），再写目标画面与各自关系，最后交代哪些保持不变——**单段**。与 Qwen 的 `i2i` 是同一个下拉项，按技能预设自动分家族。
*   **`t2i`**（在 `Prompt (T2V/T2I)` 节点，零素材）：英文整图描述（用途 / 构图 / 主体 / 风格 / 画面文字），并给宽高比；画面里的文字用引号逐字保留原语言。

**输出契约（与 QWI 同款，方便下游解析）**：第一行 `宽高比：W:H`（官方允许 1:3 ~ 3:1）→ 空一行 → `===== PROMPT =====` → 只放提示词正文。

**质量层（零打断，与 H3/QWI 同一套开关）**：首行缺「宽高比：」、缺分隔行、比例越界（超 1:3~3:1）、比例混进正文、空话质量词、i2i 正文分段、多图缺 `<Picture N>`、用户引号文字丢失——都只记日志。额外一层**确定性重排**：模型若照官方原生格式输出 ```text 围栏 + `Aspect ratio: 3:4`，节点会自动改写成上面的契约（幂等，重复运行不再动）。

**怎么用**：
*   `aspect_ratio` 填 `3:4` / `16:9` / `1:1`（留空由模型按构图判断）；`constraints` 写不许改的内容；`reference_context` 写人物身份 / 关系。
*   **同家族 Skill 可替换**：`h3-image*` 前缀的自家 / 第三方 Skill 能直接挂进 H3-Image 预设；H3 视频、`qwen-image*`、`moss*` 家族的 Skill 会被忽略并回退内置（日志里说一声）。
*   **auto 会自己判断**：有参考图 → 走 i2i（预加载 `edit-en.txt`）；没有 → 走 t2i（预加载 `t2i-en.txt`）。附录按任务只注入一本，不会两份都塞。

## 🛠️ 安装与推送

1. 在 `custom_nodes` 目录下运行：
   `git clone https://github.com/gnrsbassoutlook/ComfyUI-TrucyNodes.git`
2. 重启 ComfyUI。
3. 推送本地更新：
   ```bash
   git add .
   git commit -m "feat: complete rebranding and feature integration"
   git push origin main
   ```

> ⚠️ push 前注意：`api_presets.json`（本地预设地址簿，含明文 API Key）与
> `__pycache__/` 已被 `.gitignore` 排除，不会误推上仓库。

### 依赖

推荐用 **ComfyUI Manager** 安装——安装时会自动执行
`pip install -r requirements.txt`；手动安装则在 ComfyUI 的 python
环境下执行同一命令。

| 依赖 | 是否必需 | 说明 |
|---|---|---|
| `requests` | ✅ 自动 | 远程 LLM / API 预设 |
| `openpyxl` | ✅ 自动 | Excel 读取节点 |
| ComfyUI-Impact-Pack | 可选 | Any-Switch / Control Bridge 节点依赖；未装仅跳过这 4 个节点，其余节点不受影响 |
| `llama-cpp-python`（CUDA/Metal） | 可选 | 仅「本地 GGUF」LLM 模式需要 |

其余依赖（torch / numpy / PIL / torchaudio）均为 ComfyUI 环境自带。

**本地 GGUF 模式**需要 `llama-cpp-python`——无需本地编译，直接去
[JamePeng/llama-cpp-python releases](https://github.com/JamePeng/llama-cpp-python/releases)
下载预编译 wheel（CUDA 12.4 / 12.6 / 12.8 / 13.1，Python 3.10~3.14，
Windows / Linux x64，以 releases 页面实际发布为准），选对应 CUDA +
Python 版本 `pip install` 即可。也支持源码编译（见 `requirements.txt`
内注释）。

---

## 🧭 主流模型参数推荐

> **先记住一条分工**：`n_ctx`（上下文长度）、思考模式、推理强度、`n_gpu_layers`、`n_batch`、KV 缓存量化、Flash Attention、mmproj 投影——**只有「本地 GGUF」在节点里调**（它们是 llama.cpp 加载期参数）；LM Studio 与远程 API 的这些参数在服务端决定（LM Studio 加载界面 / API 提供商）。
> **请求级采样参数**（`temperature` / `max_tokens` / `top_p` / `seed`）是 OpenAI 标准请求字段，三种大脑都能按请求带；`top_k` / `重复惩罚` 是 llama.cpp 专有字段，本地 GGUF 与 LM Studio 生效，严格 OpenAI 兼容 API 没有（被拒自动忽略重试）。
> **Qwen 官方采样推荐**：思考开启 `temperature=1.0 / top_p=0.95 / top_k=20`；思考关闭 `temperature=0.7 / top_p=0.80 / top_k=20`。本地 GGUF 现在可直接在节点上精确设置；LM Studio / 远程 API 侧请在其界面同步。

### 本地 GGUF（LLM Loader 的「本地GGUF」区）

| 模型 | n_ctx | 思考模式 | 推理强度 | mmproj | 说明 |
|---|---|---|---|---|---|
| Qwen3.8-27B IQ2_XXS（16G 显卡，本项目实测配置） | 16384 | 开启 | medium | 看图必须 | 5060Ti 16G 日常档；xhigh 在 IQ2 量化下收益小、明显变慢 |
| Qwen3.8-27B Q4_K_M 以上（24G+ 显卡） | 32768 | 开启 | xhigh | 看图必须 | 量化保住后 xhigh 才划算 |
| Qwen3-VL / Qwen3.5-VL / Qwen3.6-VL 系列 | 16384~32768 | 按模型（Qwen3-VL 走 force_reasoning） | — | 必须 | VL 系不装 mmproj 看不了图 |
| 7B~14B 小模型 | 8192 | 关闭或 low | low | 可选 | 快但格式漂移多，适合打标/粗排，别碰 H3 大 skill |

本地通用规则：

- H3 大 skill 上下文至少 8192；每张 1280 边参考图约吃掉 1K+ token，3 张图 + skill 正文轻松过 8K——**n_ctx 开 16384 更稳**
- `n_gpu_layers=-1`（全上 GPU）；爆显存按这个顺序救：调小它 → 降 `n_ctx` → 把「参考图最长边」降到 768/512
- `n_batch` 512 是速度/显存平衡点，爆显存可降到 256
- **提速控件（学 llama-TE，仅本地 GGUF）**：「KV缓存K/V类型 = q8_0」省显存，大模型+长上下文常常还更快（质量代价很小；默认「不指定」保持 llama.cpp 原生 f16，零行为变化）；「Flash Attention」三态：不开启 = 不碰 llama.cpp 默认，开启/关闭 = 显式覆盖。两者都是加载期参数，改动会触发一次模型重载
- 推理完就让出显存：执行节点（Chat / Prompt / VLM Runner）开「**推理后自动卸载**」（默认关，仅本地 GGUF 生效；下次推理会重新加载模型，略慢），或继续用专用的「卸载模型」节点

### 局域网 LM Studio

| 模型 | 服务端 n_ctx | 节点 temperature | 节点 max_tokens | 说明 |
|---|---|---|---|---|
| gemma-4-e4b-it | ≥ 16384（8192 会思考爆量） | 0.7 | 4096 | 会读约束但不收敛思考；生产建议换 Qwen 系 |
| qwen3-vl / qwen3 系 | 16384 | 0.7（思考开则 1.0） | 4096 | 轻量看图/打标好用 |
| 其他 | 模型上限的 1/4~1/2 | 0.7 | 4096 | n_ctx 与思考开关在 LM Studio 加载界面设，不进 ComfyUI 节点 |

### 远程API

| 模型 | temperature | max_tokens | 说明 |
|---|---|---|---|
| deepseek-chat | 0.7（H3/QWI 结构化 0.3~0.5） | 4096~8192 | 已支持图片；上下文服务端管，节点只调采样 |
| deepseek-reasoner | 保持默认（思考型自控） | ≥ 8192 | 思考也占 max_tokens，给小了会被截断 |
| gpt-4o / gpt-4.1 等 | 0.7 | 4096~8192 | 通用；部分新模型只支持推理强度档位，按模型文档 |
| gemini-\*-flash-lite（中转） | 0.7 | 4096 | 轻量快；看图可用，细节偶有误判 |
| 中转站其他模型 | 0.7 | 4096 | 以站点文档为准；用「API预设」下拉一键切换 |

### 按任务选采样（三个执行节点通用）

| 任务 | temperature | max_tokens | 说明 |
|---|---|---|---|
| H3 视频提示词 | 0.3~0.5 | ≥ 4096 | 结构化输出要稳，低温防分镜乱跑 |
| QWI 图像提示词 | 0.5~0.7 | ≥ 4096 | — |
| MOSS caption（含 t2i 别名） | 0.6~0.8 | ≥ 2048 | 长散文，需要展开细节 |
| MOSS layout | 0.4~0.6 | ≥ 4096 | JSON 字段多，高温易漏 items/bbox；坐标错了下面质量层会报 |
| VLM 图片/视频描述 | 0.3~0.5 | 2048~4096 | 描述要准，别让模型发挥 |
| Chat 创意对话 | 0.8~1.0 | 4096 | 越发散越有灵感，也越容易跑题 |

### max_tokens 该填多大（先判「是不是思考模型」）

`max_tokens` 是**一次回复总共能吐多少 token**，不是「正文能有多长」——思考型模型的思考（reasoning）从同一份额度里扣。所以先按模型类型定档，再按任务加码。

| 模型类型 | 起步 | 推荐 | 说明 |
|---|---|---|---|
| 非思考型：gpt-4o / gpt-4.1 / deepseek-chat / Qwen 关思考 / gemini-\*-flash-lite | 4096 | 4096~8192 | 只有正文占额度，够 H3 长稿用 |
| 思考型·中等：gemini-\*-flash / Qwen 思考开（low~medium） | 8192 | 8192 | 思考常吃 500~1500 token，正文另算 |
| 思考型·高强度：deepseek-reasoner / 推理强度 high~xhigh | 12288 | 12288~16384 | 长链思考叠加 H3 六段式，最容易撞顶 |
| 节点上限 | 32768 | — | 中转站常在服务端压得更低（4096/8192），填再大也会被静默截断 |

> **真实踩坑（2026-10-31 实测，`gemini-3.8-flash` 经中转站）**：`max_tokens=64` 时返回 `finish_reason=length`、`completion_tokens=124`，**其中 123 全是 reasoning**，`content` 直接是空字符串——节点拿到空提示词，看起来像「模型没输出」。改成节点默认 4096 后，同一请求连打 5 次全部正常（5~7 秒，正文 254~453 字）。**思考型模型别低于 2048。**

### max_tokens 按任务推荐（上面「按任务选采样」里 max_tokens 列的细化）

按「这次要模型写多长的正文」来选，括号内是正文的典型规模（中文按 1 字 ≈ 1 token 保守估）。思考型模型再叠加上表的思考余量。

| 任务 | 正文典型规模 | 非思考型 | 思考型 | 说明 |
|---|---|---|---|---|
| QWI·t2i（文生图） | 单段 150~300 字 | 2048 | 4096~8192 | 最短的一类，2048 就够 |
| QWI·i2i（图片编辑） | 单段 200~450 字，多图要逐图解耦 | 3072~4096 | 8192 | 参考图越多、要保留的属性越多，正文越长 |
| H3·t2va（纯文生视频） | 六段式 800~1500 字 | 4096 | 8192 | 六段少一段，基本就是被截断 |
| H3·i2va / fl2va / l2va（图生视频） | 六段 + 首帧衔接，1000~1800 字 | 4096~6144 | 8192~12288 | 要写清「从首帧怎么动到末帧」 |
| H3·ref2va（参考生视频） | 六段 + 逐张参考图点名，1500~2500 字 | 8192 | 12288 | 9 图 + 3 音全接满时最长，别省 |
| MOSS·caption | 长散文 300~600 字 | 2048~3072 | 6144 | 要展开细节 |
| MOSS·layout | 紧凑 JSON（字段多，易膨胀） | 4096 | 8192 | 被截断会缺 `]` / `}`，质量层会报 |
| VLM 图片/视频描述 | 200~600 字 | 2048~4096 | 6144 | 描述要准，别让模型发挥 |

> **节点默认值**：两个提示词节点（`Prompt (T2V/T2I)` 与 `Prompt (Ref2V/I2I)` 共用同一段参数定义）默认都是 **8192**，可调范围 1024~32768；`Chat Trucy` 默认 4096；`VLM Runner Trucy` 默认 2048（只写短描述，够用）。QWI·t2i / i2i 填 4096 也够，8192 只是留余量——上限不是硬性消耗，模型该停就停，不会多花钱。

**怎么判断填少了**

- **日志里有 `[TrucyLLM·LLM] LLM: 输出被 max_tokens=… 截断（其中思考 X/Y）`** → 这就是被截断，按提示加大（思考占比过半时它还会建议 8192 起）
- **日志里有 `LLM: 正文为空…`** → 中转站有时把 `finish_reason` 报成 `stop` 骗人，先按提示把 max_tokens 调到 4096~8192 再试，仍为空才去查模型名/余额/合规
- 输出断在半句、H3 六段只写到第三四段、JSON 缺右括号 → 一定是被截断，直接翻倍
- 质量层报「输出过短（N 字符），可能被截断」→ 同上
- 思考型模型偶尔吐空字符串 → 先怀疑额度被思考吃光（不是网络问题），加到 8192 再看

填多了只有一个代价：慢一点、贵一点（多数服务端按实际生成计费，没用完的额度不收费），不影响格式与质量。拿不准就往上给。

### 控件速查（补课向）

| 控件 | 大白话 | 什么时候调 |
|---|---|---|
| `n_ctx` | 模型的工作台：skill 正文 + 图片 token + 生成全摊在这块台面上 | 报 context exceeded 就加大，或缩图/缩 n_ctx |
| 思考模式 | 思考型模型的开关：开 = 质量高但慢 | H3 这种格式严的活建议开 |
| 推理强度 | 思考开启才有效：xhigh 最慢最细 / medium 均衡 / low 最快 | IQ2 量化用 medium 就够 |
| `n_gpu_layers` | 模型有多少层放显卡：-1 全放，0 纯 CPU | 爆显存往下调（如 20） |
| `n_batch` | 提示词一次吞多少 token：越大越快越吃显存 | 爆显存降到 256 |
| KV缓存K/V类型 | （仅本地 GGUF，llama.cpp）KV 缓存存多精细：q8_0 省显存常常还更快 | 大模型/长 ctx 上 q8_0；默认「不指定」= 原生 f16 |
| Flash Attention | （仅本地 GGUF，llama.cpp）注意力计算加速，开了通常更快更省 | 先试「开启」；环境别扭就「关闭」；默认「不开启」不动原生 |
| `temperature` | 越高越发散：0.3 稳定复现，1.0 创意发散 | 见上方任务表 |
| `max_tokens` | 一次最多吐多少 token；思考型模型的思考也占额度 | 日志出现「输出被 max_tokens=… 截断」就加大 |
| `top_p` | 每步只从概率前 top_p 的候选里抽（OpenAI 标准字段，本地/LM Studio/远程都生效） | Qwen 参考：思考 0.95 / 非思考 0.80；0 = 不指定 |
| `top_k` | 每步只留概率前 k 个候选（llama.cpp 专有：本地 + LM Studio 生效） | Qwen 参考：20；0 = 不指定 |
| `重复惩罚` | >1 治复读机（llama.cpp 专有：本地 + LM Studio 生效） | 模型复读时试 1.05~1.15；1.0 = 不指定 |
| `seed` | 固定随机种子，同样输入结果可复现（OpenAI 标准字段） | A/B 对比提示词改动时固定；0 = 不指定（随机） |
| 保留思考过程 | 输出里保留模型的 `<think>` 思考块（仅本地 GGUF 思考型模型） | 想检查模型思路时开；默认关 |
| 参考图最长边 | 发图前缩到多小 | 小 ctx 时 768/512 防挤爆 |
| 推理后自动卸载 | 推理完把模型扔出显存（下次推理重新加载，略慢） | 后面要出图/采样抢显存时开；远程大脑下无效 |

## 📄 License
MIT License
