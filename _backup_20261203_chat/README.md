# 🎬 ComfyUI-TrucyNodes
**The All-in-One Cinematic Suite for AI Storyboarding, Asset Fusion, Production Logic, and LLM-Driven Prompting.**

---

## 📖 Overview
ComfyUI-TrucyNodes is a professional toolkit designed for AI cinematography workflows. It bridges the gap between creative scriptwriting and final high-fidelity visual production. Whether you are managing hundreds of text prompts, loading storyboard assets by index, building recursive rendering loops, running local GGUF language models through skill executors, or driving the MiniMax H3 reference-to-video pipeline, TrucyNodes provides the stability and precision required for industrial-grade production.

**[🇨🇳 中文说明](./README_CN.md)**

---

### [2026-12-02 · evening] Task values go lowercase + MOSS leaves the material node + six sample workflows

🧭 **Strict classification: what each family can actually do** (this table is the source of truth; the dropdowns are just entry points)

| Family (skill preset) | Official skill | Official capabilities (strict) | Dropdown values | Which node |
|---|---|---|---|---|
| **H3 Video** `H3（MiniMax 视频提示词）` | `h3-prompt-writing` | Text-to-video `t2va`; **i2v**: `i2va` first frame / `fl2va` first+last / `l2va` last frame; **ref2v**: `ref2va` full reference | `t2va` `i2va` `fl2va` `l2va` `ref2va` | `t2va` on **Prompt (T2V/T2I)**; the other four on **Prompt (Ref2V/I2I)** |
| **Qwen-Image 2.1** | `qwen-image-2-1-prompter` | Text-to-image `t2i`; **i2i**: `i2i` (multi-reference included) | `t2i` `i2i` | `t2i` on **Prompt (T2V/T2I)**; `i2i` on **Prompt (Ref2V/I2I)** |
| **H3-Image** | `h3-image-prompt-writing` | Text-to-image `t2i`; **i2i**: `i2i` (multi-reference included) | `t2i` `i2i` | same as above |
| **MOSS-Image** | `moss-image-prompt-enhancer` | `caption` (image prompt) / `layout` (pixel layout); **no i2i** | `t2i` (alias) `caption` `layout` | all on **Prompt (T2V/T2I)**; **never in the material node** |

⚠️ **i2i / i2v / ref2v are three different things**

*   **i2i (image editing) — the input image is *material to be changed*, not a frame.** Single-image retouch and multi-image reference compositing are **the same task** — multi-reference is just a way of using i2i, not a separate category. Hence one `i2i`: 1 image = plain edit, 2–9 images = multi-reference editing. Qwen tags with `<imageN>`, H3-Image with `<Picture N>`; both accept multiple images (16 upstream, 9 slots here).
*   **i2v (image-to-video) — the input image *is a frame*.** `i2va` anchors the first frame, `fl2va` brackets first and last, `l2va` gives the final frame and works backwards. The image has a fixed position on the timeline.
*   **ref2v (full-reference video) — the input image/audio *defines* subject, style, props, set; it is never a frame.** `ref2va` uses a completely different six-section format (`subject_definitions` → `summary` → `retention_analysis` → `detailed_description` → `overall_soundscape` → `non_diegetic_music`) describing how each reference manifests and how much is retained — not "move from this frame to that frame".
*   One line: **i2i edits, i2v pins a frame, ref2v casts a role.**

📌 **Three dropdown rules**
*   **All lowercase, no prefix**: `i2va`, not `H3·I2VA`; one `i2i`, not `QWI·Edit` / `H3I·Edit`. The family comes from the skill preset; a task that doesn't belong to it is reported and reverted to `auto`.
*   **`t2i` and `i2i` are shared entries**: the same `t2i` serves Qwen / H3-Image / MOSS, the same `i2i` serves Qwen / H3-Image — dispatched by preset, no node hopping.
*   **MOSS `t2i` is an alias** for `caption` (its official skill only defines caption / layout); appendix loading follows caption, so the layout coordinate rules are not injected.
*   **MOSS is not in the material node**: the official MOSS-Image has only two text-to-image deliverables and no i2i, so it is filtered out of `Prompt (Ref2V/I2I)`'s preset list. When MOSS ships Edit, remove the filter on `素材预设选项` and it comes back automatically.
*   **Prefix-era and uppercase values still run** (`H3·I2VA` / `QWI·Edit` / `H3I·T2I` / `T2I` / `Caption`): the node strips the prefix, lowercases, and maps the old `Edit` to `i2i`; they just can't be picked from the dropdown anymore.

🧪 **Sample workflows now number six** (`workflow/`): `01_H3_prompt` (t2va), `02_QWI_T2I_prompt`, `03_MOSS_caption_prompt`, `04_H3Image_T2I_prompt`, `05_MOSS_T2I_prompt` (alias), `06_H3Image_i2i` (with a LoadImage — switch the preset to Qwen for QWI i2i).

### [2026-12-02] New H3-Image family: MiniMax official image prompting (H3 video untouched)
🖼️ **Fourth family `H3-Image（MiniMax 图像提示词）`** — `skills/h3-image-prompt-writing` from `MiniMax-AI/MiniMax-H3-Image` is bundled (`SKILL.md` + `references/t2i-en.txt` + `references/edit-en.txt`). Two tasks: **T2I** (on `Prompt (T2V/T2I)`) and **Edit** (on `Prompt (Ref2V/I2I)`, `<Picture N>` in supplied order — shares the dropdown entry with Qwen's Edit).
🧱 **H3 video is byte-for-byte unchanged** — same preset, same `h3-prompt-writing`, same `base-en.txt` / `ref-en.txt`, same six-section format and time codes. H3-Image is a different spec that only shares the `<Picture N>` tags. Preset and task values stored in old graphs still resolve.
📐 **Same output contract as QWI**: `宽高比：W:H` → blank line → `===== PROMPT =====` → body. If the model answers in the native ```` ```text ```` + `Aspect ratio: 3:4` shape, the node rewrites it deterministically (idempotent).
🛡️ **H3-Image quality checks (log-only)**: missing ratio line or separator, ratio outside 1:3–3:1, ratio leaking into the body, filler quality words, multi-paragraph i2i bodies, missing `<Picture N>` on multi-image edits, lost quoted text.
🔎 **Auto decides**: images present → Edit (`edit-en.txt`), none → T2I (`t2i-en.txt`); only one appendix is injected. `h3-image*` skills bind directly; cross-family skills are ignored with a fallback log.

### [2026-10-29] Prompt node split by "does this run eat material" + pick skill files right on the node
✂️ **One node becomes two, each with its own dropdown** — the old `Prompt (H3/QWI)` packed 10 task values (six input shapes across three families) into one dropdown, and a text-to-image run still had 9 image + 3 audio sockets hanging below it. Now it is split by input shape:
*   **`Prompt (T2V/T2I)`**: zero media slots, dropdown `auto / t2va / t2i / caption / layout`. Pure text-to-video, text-to-image (Qwen / H3-Image / MOSS) and both MOSS tasks — **MOSS only appears here**.
*   **`Prompt (Ref2V/I2I)`**: the same 9 image + 3 audio slots, dropdown `auto / i2va / fl2va / l2va / ref2va / i2i` (**no MOSS** — it has no i2i). First-frame, first-last-frame, last-frame, full-reference and i2i image editing (one `i2i` shared by Qwen and H3-Image).
*   **Values carry no prefix; the preset picks the family**: one `t2i` serves Qwen / H3-Image / MOSS and one `i2i` serves Qwen / H3-Image. Values stored in older graphs (`H3·T2VA`, `QWI·Edit`) still run — they just aren't listed anymore.
🧩 **A "选择 .md 文件" button on Skill Loader** — the two paste-the-body fields are now hidden behind a file picker: `.md` / `.txt`, **multi-select supported** (the first file, preferring `SKILL.md`, becomes the body and the rest are appended as `===== filename =====` blocks, i.e. body + references in one shot). The dropdown flips to *auto*, the status line reports file name and appendix count, "清除" reverts. Pure browser-side reading, nothing leaves the machine.
🎯 **Cross-family picks say so** — the new node's values carry no family prefix, so picking a task that doesn't belong to the current preset (e.g. `T2VA` under Qwen-Image-2.1) logs "task X does not belong to family Y, falling back to Auto" instead of quietly doing something else.

### [2026-10-27] Third prompt family: MOSS-Image official Prompt Enhancer
🎨 **New `MOSS-Image（提示词增强）` preset** — the Prompt node's skill preset grows from two families to three, adding MOSS's official `moss-image-prompt-enhancer` (bundled at `skills/moss-image-prompt-enhancer/`). Task dropdown gains **MOSS·Caption / MOSS·Layout** (now on the `Prompt (T2V/T2I)` node):
*   **Caption**: expands a one-line idea into a long descriptive paragraph (subject/action/setting/camera/light/materials/palette), ready to paste into an image model, with no field wrapper.
*   **Layout**: pixel-level layout control — canvas dimensions as multiples of 16, a flat `items` array and absolute-pixel boxes. Built for posters, multi-panel designs and precise text placement.
📐 **The model does the coordinate math** — upstream ships "write draft.json → run compile_prompt.py", but the node has no shell, so the rules are internalized in the Skill and its references: `v1=floor(y1)−H//2`, `v2=floor(x1)−W//2`, `v3=ceil(y2)−H//2`, `v4=ceil(x2)−W//2`, emitted as `y,x,y,x` with negative values meaning "left of / above centre" (never clamped to zero). Layout output puts `尺寸：WxH` on the first line (a generation parameter, never inside the prompt) and a single compact JSON line after the separator.
🛡️ **New MOSS quality checks (zero interruption)** — out-of-bounds boxes, swapped axis order, missing centering, non-multiple-of-16 canvases, illegal root fields and JSON leaked into Caption mode all get logged while the output keeps flowing downstream.
⚙️ **Zero impact on existing workflows** — presets and tasks are additive enum values; the previous `H3（…）` / `Qwen-Image-2.1（…）` options are untouched, and a cross-family task selection self-corrects to Auto with a log line.

### [2026-10-17] Executor Cleanup: Generic VLM Labels + Sampling Fine-Tuning + llama.cpp Speed Knobs
🏷️ **VLM Runner labels are now generic** — connected images are tagged **图片1 … 图片8** and the video **视频1** inside the node, and the prompt asks for per-image descriptions. The H3/QWI tag dropdown is gone from this node (it never belonged to a skill workflow); Chat/Prompt keep their skill-family tag logic.
🛡️ **Null-safety on every media input** — all 8 image slots and the video port skip empty / muted / broken inputs with a log line (video mode with nothing usable gives a clear designed error, never a raw traceback).
🎚️ **Sampling fine-tuning on all three executors** (Chat / Prompt / VLM Runner): `top_p` / `top_k` / `repeat_penalty` / `seed` / `保留思考过程` — every default is "not set, not sent", so old workflows behave exactly as before. `top_p`/`seed` are standard OpenAI request fields (local + LM Studio + remote); `top_k`/`repeat_penalty` are llama.cpp-native (local + LM Studio; a strict API rejecting them triggers an automatic drop-and-retry).
⚡ **llama.cpp speed knobs on the loader** (modeled after llama-TE, Local GGUF only): KV cache K/V quantization (`q8_0` etc., default = untouched f16) and a three-state Flash Attention switch (default = don't touch llama.cpp's behavior).
🧹 The legacy generic `图片` port on Chat / Prompt is removed — the 9 numbered image slots cover it (old workflows wired to it need a one-time re-wire).

### [2026-10-16] The "Brain & Reference" Update: LLM Loader + Skill Runner + VLM Runner + MiniMax H3 ref2v
🧠 **LLM Loader Trucy** (merged from ComfyUI-TrucyLLM): the brain loader — one node, three brain types (LAN LM Studio / remote API / local GGUF). It only loads a brain and never runs a skill; its **LLM** output port feeds both the **Skill Runner Trucy** family and the **VLM Runner Trucy** node.
🛠️ **Skill Runner Trucy**: the real skill executors — Skill Loader → Chat / Prompt (H3·QWI) → Unload Model, plus the API preset address book and the zero-interruption quality layer.
👁️ **VLM Runner Trucy**: image + video reasoning with no skill machinery — **8 image slots or 1 video, mutually exclusive**. Local GGUF brains receive the **video file itself** (Qwen-VL reads video natively via llama.cpp mtmd + ffmpeg, with timestamps); remote brains / missing ffmpeg / failed native send automatically degrade to evenly-sampled frames. No text mode by design — that's the Chat node's job.
🎬 **ref2v Trucy**: MiniMax H3 Ref2VA reference encoding in two interchangeable forms — the cache-layer dual nodes (no prompt input on the reference encoder, so ComfyUI's built-in cache skips VAE re-encoding when only the prompt changes) and a merged single-frame node with internal LRU caching.
🧹 Cleanup: removed the long-dead legacy Klein encode nodes and the two obsolete H3 prep/prompt nodes; every remaining node is listed in this README.

### [2026-07-03] Production-Grade Pipeline Integration: Performance & Stability
🎬 Cinematic Video Loader (TrucyVideoLoaderIndex): Added a professional proxy media pipeline.
Resolution/FPS Proxying: Added dynamic downsampling and frame skipping (e.g., 4/8/12 FPS) to drastically reduce VRAM usage during audio-visual conditioning.
Intelligent Fallback: Implemented "Out-of-Bounds" protection—if an index is invalid, the node safely generates a 1kHz beep tone instead of crashing.
🚀 Trucy LTX MSR Prep: Added background-target selection logic, allowing seamless swapping of composition foundations without breaking the LTX IC LoRA alignment.
🛠️ Production Robustness: Integrated ExecutionBlocker across all bridge nodes to safely halt downstream execution, saving compute during debugging.
🏗️ Architecture Consolidation: Completed the final unification of the TrucyNodes namespace, cleaning up all obsolete Matrix references.


### [2026-06-26] The "Director's Cut" Update: Precision & Performance
🛡️ New Feature: Trucy Image Bridge (6ch/10ch): Introduced a lossless image passthrough node designed to clean up complex workspaces.
Zero Overhead: Uses pure Python pointer pass-through. Consumes 0 MB of VRAM/RAM.
Smart Blockers: Features built-in disable_out boolean toggles powered by ComfyUI's native ExecutionBlocker. Turning a channel "OFF" will physically halt all downstream nodes (KSamplers, Video Encoders) connected to it, saving massive amounts of compute time during testing.
🔢 Trucy Text To Number Converter: Simplified the input mechanism. The node now features a direct text-input box (removed forceInput), allowing manual typing while still outputting perfectly extracted Strings, Integers, and Floats.
✨ Polish & Cleanup: Refined image_adapter.py by removing redundant boolean inputs from the Bridge nodes to keep the UI clean and strictly functional.

## 🚀 Core Modules

**53 nodes in total.** Categories in the ComfyUI menu: `TrucyNodes/Logic`, `/Image`, `/Toolkit`, `/Text`, `/Excel`, `/Audio`, `/Video`, `/LLM Loader`, `/Skill Runner`, `/VLM Runner`, `/ref2v`, plus `sampling/custom_sampling/samplers` (the DMAD sampler below).

### 1. Logic & Flow Control
*   **Trucy For Loop (Start / End, 9ch / 2ch)**: High-performance recursive loop system.
    *   9ch supports **9 simultaneous data channels** (values 1-9) plus Flow and Index; 2ch is the lightweight variant.
    *   Advanced range parsing (e.g., `1-3, 5, 10-12`) with index mode and step control.
    *   Synchronous state passing across iterations.
*   **Trucy Any Switch (6ch / 10ch)**: Any-type multi-input selector — LATENT / IMAGE / AUDIO / STRING / INT / FLOAT all pass through one node.
*   **Trucy Control Bridge**: Boolean control bridge. Its `disable_out` throws ComfyUI's native ExecutionBlocker, physically halting everything downstream (no fake images, no wasted compute during debugging).
*   **Trucy Remote Toggle 6x6**: Mute/bypass whole node groups by node ID — fill in the A/B ID lists and flip behavior without touching the canvas.
*   **Trucy 5-way Mute/Bypass Nodes-Remote (TrucyMasterIntRouter)**: One master integer routes execution across five node groups by value.
*   **Trucy Frame & Seconds Converter**: Frame ↔ second conversion with rounding modes; outputs INT + FLOAT.

### 2. Image Pipeline
*   **Trucy Image Loader by Index / Image Loader (6ch)**: Directory + index loading with out-of-bounds fallback; the 6ch variant loads a sorted run of six images in one node.
*   **Trucy Image Loader (String 6/10)**: Accepts IDs (e.g., "X1") or filenames directly. Smart matching finds the right asset even with partial names; empty slots get placeholders.
*   **Trucy Image Bridge (6ch / 10ch)**: Lossless passthrough. Pure pointer passing, 0 MB overhead, with ExecutionBlocker cut-off per channel.
*   **Trucy Image Size Adapter**: The "Resolution Bridge." Perfect for **1088p -> 1080p** conversion with lossless center cropping or stretching.
*   **Trucy Asset Grid (6 / 10)**: Low-VRAM thumbnail grids to preview your visual assets, with labels and empty placeholders.
*   **Image Save (Trucy)**: Custom path + **png / jpg / webp** + quality/compression, i.e. LayerStyle's SaveImagePlus with the missing question answered: what happens on a name clash. `on_conflict` gives you `覆盖同名` (always write `_00001`, overwriting it on every run — handy when a downstream script reads a fixed path) or `自动递增` (default, continue after the highest existing number and never overwrite). PNG can embed prompt/workflow metadata; when the path is outside ComfyUI's output dir a temp preview is generated for the UI. A batch returns one path per line.

### 3. Text & Data Toolkit
*   **Trucy Text Splitter (6/10)**: Split strings with delimiter + optional bracket constraints, or **None (Direct Split)**.
*   **Trucy ID Extractor**: Snipe IDs (like `X1`) from text, with search mode and remainder output.
*   **Trucy String Slicer / Text Smart Slicer**: Surgical text cutting with custom left/right delimiters.
*   **Trucy Text Symbol Sniffer**: Pull symbols/numbers out of multi-slot text inputs.
*   **Trucy Text Cleaner**: Keyword removal and fuzzy cleanup for messy LLM or Excel output.
*   **Trucy Text to Number Converter**: Direct text input box; outputs String, Int, Float, and Boolean.
*   **Trucy Doc Loader**: Absolute-path loader for TXT / MD / DOCX with encoding auto-detection.
*   **Trucy TXT Loader by Index**: Batch load TXT scripts by index — ideal for feeding loops.
*   **Trucy Text Preview & Save**: Smart viewer/saver with auto-incrementing filenames and path fallback. Target folders accept a quoted path straight from Windows "Copy as path" (`"D://out"` == `D://out`). `on_conflict`: `覆盖同名` (default — archives the old copy into `history_subfolder`, then overwrites the main file) or `自动递增` (writes `scene_note_00001.txt`, no archiving, no overwrite).
*   **Trucy Folder Iterator**: Walk a folder with filter modes and feed file paths downstream.
*   **Trucy Dataset Saver**: Save image + caption pairs to disk for dataset building.

### 4. Excel-Driven Storyboards
*   **TrucyExcelReader**: Load a single cell from any sheet. Features **Smart Number Extraction** (regex-based) to grab parameters from messy text.
*   **TrucyExcelReader6 / TrucyExcelReader10**: Batch-read 6/10 columns per row — one Excel row drives one shot in a loop.

### 5. Audio & Video Production
*   **TrucyAudioLoaderIndex**: High-efficiency audio loading with **auto-resampling** (44.1k/48k) and a **1kHz beep fallback** for missing files.
*   **Trucy Audio Detector & Padder (AudioLengthDetector)**: Report length in seconds/frames and pad to a target length.
*   **Trucy Empty Audio Generator**: Synthesize silent audio by seconds or frames (conditioning placeholder).
*   **Trucy Save Audio**: Save AUDIO to disk in multiple formats with resampling. Its target folder accepts a quoted path too. `on_conflict`: `自动递增` (default — `Voice_00001.mp3`, `_00002`, …) or `覆盖同名` (pin `_00001` and overwrite it on every run).
*   **TrucyVideoLoaderIndex**: Professional proxy video pipeline — FPS frame skipping (4/8/12), resolution proxying, and out-of-bounds protection.
*   **TrucyVideoCombine**: Direct FFmpeg pipe encoding (lives in the VHS category). Zero intermediate files. H.264 MP4 / WebP / GIF with audio muxing. **Custom output path accepts a quoted string** (`"D://ComfyUI-Output"` — quotes are stripped automatically). `on_conflict`: `覆盖同名` (default — writes a fixed `prefix_00001.mp4` into the custom folder and overwrites it on every run) or `自动递增` (continues after the highest number in that folder, never overwrites). The VIDEO input is no longer named with a random uuid — it now uses `prefix_00001.mp4`, so the filename is predictable.

### 6. LLM Loader Trucy (brain loader)
Loads one of three brain types and outputs it on the **LLM** port. It runs no skill by itself — the same brain feeds the **Skill Runner Trucy** family (section 7) and the **VLM Runner Trucy** node (section 8).

*   **🚀 LLM Loader Trucy**: three brain types in one dropdown —
    *   **LAN LM Studio** (`http://<Mac-IP>:1234/v1`, default `gemma-4-e4b-it`)
    *   **Remote API**: DeepSeek / OpenAI / any OpenAI-compatible service (`api_base` + `api_key` + `model`; bare domains like `https://api.deepseek.com` auto-complete to `/v1`). The `model` box is a free-text required field — type any model ID, including relay/aggregator names like `gemini-3.1-flash-lite-preview`; API presets only pre-fill it and never lock it
    *   **Local GGUF**: runs `.gguf` files from `ComfyUI/models/LLM` (subfolders included) on your own GPU, with mmproj vision projector, `n_ctx` / `n_gpu_layers` / `n_batch`, and Qwen3.8-style thinking controls
    *   **Local-only speed knobs (llama.cpp, modeled after llama-TE — the fastest LLM pack in the community)**: `KV cache K/V type` (default `不指定` = untouched llama.cpp f16; `q8_0` saves VRAM and is often faster on big models with long context) and `Flash Attention` (three-state: `off` = don't touch llama.cpp's default; `on` / `off` = explicit override). These are load-time llama.cpp parameters — **they only exist for Local GGUF**; equivalent tuning for LM Studio / remote APIs happens in their own UIs

**API preset address book**: the loader node carries an `API Preset` dropdown + `+ Save as API Preset` button (saved to `api_presets.json` in the plugin folder — it contains keys in plaintext, do not share the folder).

### 7. Skill Runner Trucy (skill executors)
The real skill-executor family: **LLM Loader → Skill Loader → Chat / Prompt → Unload Model**.

*   **🚀 Skill Loader Trucy**: scans the bundled `skills/` (plus `comfyUI-llama-TE/skills` when present); fix one skill or let the brain auto-pick.
*   **🚀 Skill Runner Trucy · Chat**: brain + skill + prompt → text, with **12 reference slots** (🖼️ images 1-9 / 🎵 audio 1-3). Empty slots are skipped and logged, never crash the pipeline. (The old generic `图片` port is gone — the 9 image slots cover it with exact numbering.)
*   **🚀 Skill Runner Trucy · Prompt (T2V/T2I)**: the **zero-media-slot** variant — one LLM port, one rough sentence, task dropdown `auto / t2va / t2i / caption / layout`. Text-to-video, text-to-image (Qwen / H3-Image / MOSS) and both MOSS tasks live here — **MOSS only appears on this node**. No row of empty image/audio sockets, so the node is about half the width of its material-handling sibling.
*   **🚀 Skill Runner Trucy · Prompt (Ref2V/I2I)**: the **material-handling** variant — 9 reference-image slots + 3 reference-audio slots, task dropdown `auto / i2va / fl2va / l2va / ref2va / i2i` (**no MOSS**: it has no i2i). First-frame, first-last-frame, last-frame, full-reference and i2i image editing (one `i2i` shared by Qwen and H3-Image) live here.
    Both share one execution chain, one quality layer and one sampling-finetune set — the only difference is "does this run eat material". **The old node's class name and port list are untouched**, so saved workflows will not turn red; moving text-only tasks to the new node shortens a dropdown, it does not change capability.
*   **🧩 Third-party skills work as-is**: drop any skill folder from GitHub into `skills/`, refresh the page, and it shows up in `Skill Loader` — no appendix merging, no restart. Three rules: ① the three built-in families load `references` selectively per task, while third-party skills get **every appendix auto-injected** (max 6 files, ≤24 000 chars each, ≤48 000 chars total; anything over is skipped with a log line, never truncated); ② image presets accept same-family skills (`qwen-image*` / `moss*` prefix) and fall back to the built-in only on a cross-family pick; ③ the H3 preset accepts any skill.
    **Want to try a file right now?** `Skill Loader Trucy` now carries a **"选择 .md 文件" (pick .md file) button** — the two paste-the-body text fields it replaces are hidden. It reads `.md` / `.txt` from your disk and **accepts a multi-selection**: the first file (preferring `SKILL.md`) becomes the body, the rest are appended as `===== filename =====` blocks, so "SKILL.md + references/*.md" can arrive in one go. The skill dropdown flips to *auto* afterwards and the status line reports what was loaded and how many appendices came with it; "清除" reverts to the built-in. Reading happens in the browser — nothing leaves your machine. Session-only; for permanent use drop the folder into `skills/`.
    **Text-only works too**: all 9 image and 3 audio slots are optional, so `t2va` / `t2i` / `caption` run with **no reference material at all** — one rough sentence in, a finished prompt out. The `workflow/` folder ships **six minimal graphs** (LLM Loader → Prompt → Text Preview & Save, no diffusion/CLIP/VAE): `01_H3_prompt` (t2va), `02_QWI_T2I_prompt`, `03_MOSS_caption_prompt`, `04_H3Image_T2I_prompt`, `05_MOSS_T2I_prompt` (alias), `06_H3Image_i2i` with a LoadImage. Drag them in or open them from the *Trucy Prompt* group in the sidebar.
*   **🚀 Skill Runner Trucy · Unload Model**: frees local GGUF VRAM before sampling; attach its wildcard `upstream` input to the prompt node's output.
*   **Sampling fine-tuning** (Chat / Prompt / VLM Runner, every default = "not set, not sent"): `top_p` / `seed` are standard OpenAI request fields (local + LM Studio + remote); `top_k` / `repeat_penalty` are llama.cpp-native (local + LM Studio; strict APIs ignore them, and a 400 rejection triggers an automatic drop-and-retry); `保留思考过程` is Local-GGUF-thinking only. See section 8 for the full breakdown.
*   **Unload after inference** (on all three executors — Chat / Prompt / VLM Runner, off by default): Local GGUF only — automatically unloads the model after inference to hand VRAM back (the next inference reloads it, slightly slower). When several executors share one LLM Loader, enable it on the last one; or keep using the dedicated Unload Model node. No effect on remote APIs / LM Studio (the model isn't local).

### 8. VLM Runner Trucy (image / video reasoning)
Pure **system prompt + user prompt + images or video → text** — **no Skill Loader involved** (that's the only difference from the Skill Runner family). Modeled after `comfyUI-llama-TE`'s `QwenTE图像推理` and extended with video input.

*   **🚀 VLM Runner Trucy**: LLM (any of the three brain types) + `input mode` (**image / video — mutually exclusive, never both**) + system & user prompts → text:
    *   **Image mode**: 🖼️ reference images 1-8. The node tags them internally as **图片1 … 图片8** (generic plain-language labels — no H3/QWI skill family applies to this node), and the prompt asks the model to describe each image separately. Slot numbers are preserved (a muted/broken slot is skipped and logged, never renumbered)
    *   **Video mode**: 🎬 one video (LoadVideo output), tagged **视频1**. Local GGUF brains receive the **video file itself** — llama.cpp's mtmd decodes it via ffmpeg subprocesses (needs `ffmpeg` + `ffprobe` on PATH; ComfyUI packs usually ship them) and Qwen-VL reads it natively at ~4 fps with timestamps. Remote brains, missing ffmpeg, or a failed native send **automatically degrade to evenly-sampled frames** (`视频抽帧数`, default 8) sent as images — each frame keeps its timestamp, so temporal analysis survives the fallback
    *   Wiring both sides at once? The mode dropdown decides what goes to the brain; the other side is ignored with a log line
*   **Null-safe on every media input**: an empty / muted / broken image slot or video port is skipped with a log line (or, in video mode with nothing usable, a clear designed error) — never a raw traceback, never an empty prompt sent to the brain
*   **No text mode by design** — pure-text chat is the Skill Runner's Chat node. A mode with nothing connected fails with a clear message instead of sending an empty prompt.
*   **Sampling fine-tuning** (all three executors share these controls; every default = "not set, not sent" — old workflows keep their exact behavior):
    *   `top_p` / `seed` are **standard OpenAI request fields** — they work per-request on Local GGUF, LM Studio, and remote APIs alike
    *   `top_k` / `repeat_penalty` are **llama.cpp-native fields** — they work on Local GGUF and LM Studio; strict OpenAI-compatible APIs have no such fields (they're usually ignored, and if an endpoint rejects them with HTTP 400 the node drops them and retries once, so the pipeline never breaks)
    *   `保留思考过程` (keep thinking): Local GGUF thinking models only — keeps the inline `<think>…</think>` block instead of stripping it (remote reasoning models return thinking separately on the API side, so this switch does nothing for them)
    *   Equivalent tuning beyond temperature/top_p for remote brains belongs in the LM Studio / API provider's own UI
*   **Unload after inference** (off by default): Local GGUF only — unloads the model after inference to hand VRAM back (the next inference reloads it, slightly slower); no effect on remote brains.
*   **Note**: what actually reaches the model depends on the brain. Local GGUF needs an mmproj projector; DeepSeek's API now accepts images (returns model `deepseek-flash`) — its video mode falls back to sampled frames.

### 9. H3 ref2v Trucy (MiniMax H3 Ref2VA)
Reference-to-video conditioning for the official MiniMax H3 pipeline, in two interchangeable forms (identical reference-encoding math, verified by unit tests):

*   **🚀 H3 ref2v Trucy · Reference Encode (cache layer)**: reference images/audio + dual VAE → AV latent + ref_data. **Deliberately has no prompt input** — change the prompt and ComfyUI's built-in node cache skips VAE re-encoding entirely.
*   **🚀 H3 ref2v Trucy · Prompt Encode (exit)**: clip + prompt + upstream ref_data → positive conditioning (only this node re-runs when the prompt changes).
*   **🚀 H3 ref2v Trucy · Reference to Video (merged)**: single-frame version with the same wiring as the official `MiniMaxH3ReferenceToVideo` node; because it contains the prompt, it manages an internal LRU cache (content-level sha1 per slot + VAE instance identity + weak-ref liveness).

Both forms reuse the official helpers (`_resize` / `_encode_ref_audio` / `_empty_av_latent`), follow the official `<Picture N>` / `<Audio N>` tag scheme (slot numbers are 1-based here vs `ref_image_0` officially — purely a kwargs key name, results are identical), and are null-safe end to end. Video reference ports were removed by decision (use the official `MiniMaxH3ReferenceToVideo` node if ever needed; the collection backend stays dormant in `trucy_media.py`).

### 10. MOSS-Image Prompt Enhancer (third prompt family, bundled Skill)

The `skills/moss-image-prompt-enhancer` folder from the official `OpenMOSS/MOSS-Image` repo ships verbatim under `skills/` and backs the **`MOSS-Image（提示词增强）`** preset on the **`Prompt (T2V/T2I)`** node (the zero-media-slot one), with three dropdown entries:

*   **`t2i` (alias, the one you'll use most)**: the official skill defines only caption / layout, so `t2i` lands on `caption` — appendix loading follows caption too, keeping the layout coordinate rules out of the prompt.
*   **`caption`**: one rough idea → a long descriptive paragraph (subject / action / setting / camera / light / materials / palette), ready to paste into any image model, **with no field wrapper**.
*   **`layout`**: pixel-level layout control (the "put this exactly there" ability, Ideogram-style) — a canvas whose width/height are multiples of 16, a flat `items` array and absolute-pixel boxes, for posters, multi-panel designs and precise text placement.

> **MOSS lives only on `Prompt (T2V/T2I)`**: the official skill has no i2i, so it is filtered out of `Prompt (Ref2V/I2I)`'s preset dropdown. When MOSS ships Edit, drop the filter on `素材预设选项` in `trucy_skill_runner.py` and it returns.

**Output contract (layout)**: line one is `尺寸：WxH` (a generation parameter, **never part of the prompt**) → blank line → `===== PROMPT =====` → after the separator, **a single compact JSON line** whose only root fields are `summary` / `items` / `bbox_coord_space` / `bbox_format` (the last two fixed to `abs_centralized` / `yxyx`).

**The model does the coordinate math, not you**: upstream ships "write draft.json → run compile_prompt.py", but the node has no shell and no filesystem, so the rules are internalized in the Skill and `references/compile-rules.md` — `v1=floor(y1)−H//2`, `v2=floor(x1)−W//2`, `v3=ceil(y2)−H//2`, `v4=ceil(x2)−W//2`, emitted as `y1,x1,y2,x2`; **negative values mean "left of / above centre" and are correct — never clamp them to zero**.

**Quality layer (zero interruption, same switch as H3/QWI)**:
*   Missing centering — the node applies a **deterministic fix**: if every box is non-negative and inside the canvas, it is treated as "raw top-left pixels were written" and the centre is subtracted (idempotent; re-running changes nothing). Mixed state (some negatives already) or out-of-bounds boxes are reported, never guessed.
*   Log-only issues: canvas not a multiple of 16, missing `尺寸：` line, missing `===== PROMPT =====`, unparsable JSON, illegal or missing root fields, wrong `bbox_coord_space` / `bbox_format`, out-of-bounds boxes, swapped order (xyxy), JSON leaked into caption mode, and filler words such as 8K / masterpiece.

**How to run it**:
*   **Text-only is enough**: all 9 image and 3 audio slots are optional — connect nothing. `workflow/03_MOSS_caption_prompt.json` is a ready minimal graph (LLM Loader → Prompt → Text Preview & Save).
*   **Sampling**: caption 0.6–0.8 / max_tokens ≥2048; layout 0.4–0.6 / ≥4096 (layout is a long JSON body — high temperature drops `items` or skews bboxes, and the quality layer will flag it).
*   **Same-family skills are swappable**: any `moss*`-prefixed skill of your own or from third parties binds to the MOSS preset; H3-style or `qwen-image*` skills are ignored with a fallback to the built-in (cross-family picks only get a log line).
*   **MOSS is a text-to-image Skill** with no image-editing task — which is why it is absent from the material node's presets. To modify an image use `Qwen-Image-2.1 · i2i` or `H3-Image · i2i`.

### 11. H3-Image Prompt Writing (fourth prompt family, bundled Skill)

`skills/h3-image-prompt-writing` from the official `MiniMax-AI/MiniMax-H3-Image` repo ships under `skills/` (`SKILL.md` + `references/t2i-en.txt` + `references/edit-en.txt`) and backs the **`H3-Image（MiniMax 图像提示词）`** preset.

**It is a separate spec from H3 video, and H3 video is untouched**: the `H3（MiniMax 视频提示词）` preset still runs `h3-prompt-writing` (`base-en.txt` / `ref-en.txt`, six sections, time codes, soundscape) exactly as before. H3-Image only uses `h3-image-prompt-writing` (whole-image English description + aspect ratio). The two share nothing but the `<Picture N>` tag scheme.

Two tasks:

*   **`i2i`** (on `Prompt (Ref2V/I2I)`, with reference images; 16 upstream, 9 slots here): define each source with `<Picture N>` in supplied order (subject / identity / property / composition / text), then the target and each source's role, then what is preserved — **one paragraph**. Same dropdown entry as Qwen's `i2i`; the preset picks the family.
*   **`t2i`** (on `Prompt (T2V/T2I)`, no media): a whole-image English description (purpose / layout / subject / style / on-image text) plus an aspect ratio. On-image text keeps its own language and is quoted verbatim.

**Output contract (same shape as QWI, easy to parse downstream)**: line one `宽高比：W:H` (the official range is 1:3 – 3:1) → blank line → `===== PROMPT =====` → the prompt only.

**Quality layer (zero interruption, same switch as H3/QWI)**: missing ratio line, missing separator, ratio out of range, ratio leaking into the body, filler quality words, multi-paragraph i2i bodies, missing `<Picture N>` on multi-image edits and lost quoted user text are all log-only. On top of that, a **deterministic rewrite**: if the model answers in the skill's native shape (```text fence + `Aspect ratio: 3:4`), the node converts it to the contract above (idempotent).

**How to run it**:
*   Set `aspect_ratio` to `3:4` / `16:9` / `1:1` (empty lets the model pick from the layout); `constraints` for must-not-change items; `reference_context` for identity / relationships.
*   **Same-family skills are swappable**: any `h3-image*` skill binds to the preset; H3-video, `qwen-image*` and `moss*` skills are ignored with a log line and the built-in is used.
*   **auto decides for you**: images present → i2i (preloads `edit-en.txt`); none → t2i (preloads `t2i-en.txt`). Only one appendix is injected, never both.

## 🛠️ Installation
1. `cd custom_nodes`
2. `git clone https://github.com/gnrsbassoutlook/ComfyUI-TrucyNodes.git`
3. Restart ComfyUI.

### Dependencies

**ComfyUI Manager** is recommended — it automatically runs
`pip install -r requirements.txt` when installing this pack. Manual install:
run the same command inside your ComfyUI python environment.

| Dependency | Required? | Notes |
|---|---|---|
| `requests` | ✅ auto | Remote LLM / API presets |
| `openpyxl` | ✅ auto | Excel reader nodes |
| ComfyUI-Impact-Pack | Optional | Any-Switch / Control Bridge nodes. If missing, only those 4 nodes are skipped — everything else still registers |
| `llama-cpp-python` (CUDA/Metal) | Optional | Only needed for the **Local GGUF** LLM mode |

Everything else (torch / numpy / PIL / torchaudio) ships with ComfyUI itself.

**Local GGUF mode** needs `llama-cpp-python` — no compiling required. Grab a
pre-built wheel from [JamePeng/llama-cpp-python releases](https://github.com/JamePeng/llama-cpp-python/releases)
(CUDA 12.4 / 12.6 / 12.8 / 13.1, Python 3.10–3.14, Windows / Linux x64 — see
the releases page for the exact list) and `pip install` the whl matching your
CUDA + Python version. Building from source is also supported (see the
comments in `requirements.txt`).

---

## 🧭 Model & Parameter Recommendations

> **One rule to remember first**: `n_ctx`, thinking mode, reasoning effort,
> `n_gpu_layers`, `n_batch`, KV cache quantization, Flash Attention and the mmproj
> projector are **only tuned inside the node for Local GGUF** (they are llama.cpp
> load-time parameters). For LM Studio and remote APIs those live server-side
> (the LM Studio load screen / your API provider).
> **Request-level sampling** (`temperature` / `max_tokens` / `top_p` / `seed`) are
> standard OpenAI request fields — all three brain types accept them per request.
> `top_k` / `repeat_penalty` are llama.cpp-native: Local GGUF and LM Studio honor
> them; strict OpenAI-compatible APIs don't have those fields (a 400 rejection
> triggers an automatic drop-and-retry).
> **Qwen official sampling**: thinking ON → `temperature=1.0 / top_p=0.95 /
> top_k=20`; thinking OFF → `temperature=0.7 / top_p=0.80 / top_k=20`. Local GGUF
> can now set these precisely on the node; mirror them in the LM Studio / API UI.

### Local GGUF (the loader's Local GGUF section)

| Model | n_ctx | Thinking | Reasoning effort | mmproj | Notes |
|---|---|---|---|---|---|
| Qwen3.8-27B IQ2_XXS (16 GB card — this project's tested config) | 16384 | ON | medium | required for vision | Daily driver on a 5060Ti 16 GB; xhigh gains little at IQ2 and is much slower |
| Qwen3.8-27B Q4_K_M+ (24 GB+ card) | 32768 | ON | xhigh | required for vision | xhigh only pays off once quantization is gentler |
| Qwen3-VL / Qwen3.5-VL / Qwen3.6-VL series | 16384–32768 | per model (Qwen3-VL uses force_reasoning) | — | required | VL models cannot see images without an mmproj |
| 7B–14B small models | 8192 | OFF or low | low | optional | Fast but drifts on strict formats — fine for tagging, keep away from the big H3 skill |

Local ground rules:

- The H3 skill needs at least 8192 ctx; each 1280-px reference image costs ~1K+
  tokens, so 3 images + skill text blow past 8K easily — **16384 is the safe pick**
- `n_gpu_layers=-1` (everything on GPU); when VRAM runs out, rescue in this
  order: lower it → lower `n_ctx` → drop 参考图最长边 (max image edge) to 768/512
- `n_batch` 512 is the speed/VRAM sweet spot; drop to 256 under pressure
- **Speed knobs borrowed from llama-TE** (Local GGUF only): `KV cache K/V type =
  q8_0` saves VRAM and is often faster on big models with long context (quality
  cost is small; default `不指定` keeps llama.cpp's native f16 — zero behavior
  change). `Flash Attention` is three-state: `不开启` doesn't touch llama.cpp's
  default, `开启` / `关闭` explicitly override. Both are load-time parameters, so
  changing them reloads the model once
- To hand VRAM back right after inference: enable **推理后自动卸载** (unload
  after inference) on the executor node (off by default, Local GGUF only — the
  next inference reloads the model, slightly slower), or keep using the
  dedicated Unload Model node

### LAN LM Studio

| Model | Server-side n_ctx | Node temperature | Node max_tokens | Notes |
|---|---|---|---|---|
| gemma-4-e4b-it | ≥ 16384 (8192 makes thinking explode) | 0.7 | 4096 | Reads constraints but never converges its thinking; for production prefer a Qwen |
| qwen3-vl / qwen3 series | 16384 | 0.7 (1.0 with thinking on) | 4096 | Lightweight vision/tagging workhorse |
| others | ¼–½ of the model's max | 0.7 | 4096 | n_ctx and the thinking switch live in the LM Studio load screen, not in ComfyUI |

### Remote API

| Model | temperature | max_tokens | Notes |
|---|---|---|---|
| deepseek-chat | 0.7 (0.3–0.5 for structured H3/QWI) | 4096–8192 | Accepts images now; context is server-side — the node only tunes sampling |
| deepseek-reasoner | leave default (thinking model self-regulates) | ≥ 8192 | Thinking also burns max_tokens — too small gets truncated |
| gpt-4o / gpt-4.1 etc. | 0.7 | 4096–8192 | General purpose; some newer models only expose reasoning-effort tiers — check their docs |
| gemini-\*-flash-lite (relay) | 0.7 | 4096 | Fast and light; vision works, occasional detail misreads |
| other relay models | 0.7 | 4096 | Follow the provider's docs; switch instantly via the API Preset dropdown |

### Sampling by task (all three executor nodes)

| Task | temperature | max_tokens | Notes |
|---|---|---|---|
| H3 video prompt | 0.3–0.5 | ≥ 4096 | Structured output wants stability — low temp keeps storyboards in line |
| QWI image prompt | 0.5–0.7 | ≥ 4096 | — |
| MOSS caption (incl. `t2i` alias) | 0.6–0.8 | ≥ 2048 | Long prose, needs room to develop |
| MOSS layout | 0.4–0.6 | ≥ 4096 | Many JSON fields; high temperature drops items/bbox — the quality layer flags bad coordinates |
| VLM image/video description | 0.3–0.5 | 2048–4096 | Descriptions must be accurate — don't let the model improvise |
| Chat / creative talk | 0.8–1.0 | 4096 | More divergence, more ideas — and more drift |

### How big should `max_tokens` be? (check "thinking or not" first)

`max_tokens` is **how many tokens one reply may produce in total**, not "how long the body can be" — a thinking model's reasoning is charged to the same budget. So pick by model type first, then scale by task.

| Model type | Start at | Recommended | Notes |
|---|---|---|---|
| Non-thinking: gpt-4o / gpt-4.1 / deepseek-chat / Qwen with thinking off / gemini-\*-flash-lite | 4096 | 4096–8192 | Only the body counts, enough for long H3 prompts |
| Thinking · moderate: gemini-\*-flash / Qwen with thinking on (low–medium) | 8192 | 8192 | Reasoning typically eats 500–1500 tokens on top of the body |
| Thinking · heavy: deepseek-reasoner / reasoning effort high–xhigh | 12288 | 12288–16384 | Long chains plus the six-section H3 format hit the ceiling first |
| Node maximum | 32768 | — | Relay providers often cap lower server-side (4096/8192), so larger values get silently truncated |

> **Field-tested failure (2026-10-31, `gemini-3.8-flash` via a relay)**: with `max_tokens=64` the response came back `finish_reason=length`, `completion_tokens=124` of which **123 were reasoning**, and `content` was an empty string — the node received a blank prompt and it looked like "the model produced nothing". Raising it to the node default 4096 made the same request succeed 5 out of 5 times (5–7 s, 254–453 characters of body text). **Never go below 2048 on a thinking model.**

### Recommended `max_tokens` by task (detail for the max_tokens column above)

Pick by "how long is the body this time"; sizes are typical body length (Chinese ≈ 1 token per character, conservatively). Thinking models add the reasoning headroom from the table above.

| Task | Typical body size | Non-thinking | Thinking | Notes |
|---|---|---|---|---|
| QWI·t2i (text to image) | one paragraph, 150–300 chars | 2048 | 4096–8192 | The shortest kind — 2048 is plenty |
| QWI·i2i (image edit) | one paragraph, 200–450 chars, per-image decoupling | 3072–4096 | 8192 | More reference images and attributes to preserve → longer body |
| H3·t2va (text to video) | six sections, 800–1500 chars | 4096 | 8192 | A missing section almost always means truncation |
| H3·i2va / fl2va / l2va (image to video) | six sections + first-frame handoff, 1000–1800 chars | 4096–6144 | 8192–12288 | Must describe how it moves from the first frame to the last |
| H3·ref2va (reference to video) | six sections + per-reference naming, 1500–2500 chars | 8192 | 12288 | Longest case with all 9 image + 3 audio slots filled — don't skimp |
| MOSS·caption | long prose, 300–600 chars | 2048–3072 | 6144 | Needs room to develop detail |
| MOSS·layout | compact JSON (many fields, grows fast) | 4096 | 8192 | Truncation drops `]` / `}` — the quality layer will flag it |
| VLM image/video description | 200–600 chars | 2048–4096 | 6144 | Descriptions must be accurate — don't let the model improvise |

> **Node defaults**: both prompt nodes (`Prompt (T2V/T2I)` and `Prompt (Ref2V/I2I)` share one parameter block) default to **8192**, range 1024–32768; `Chat Trucy` defaults to 4096; `VLM Runner Trucy` to 2048 (short descriptions only). QWI·t2i / i2i are fine at 4096 — 8192 just leaves headroom, and a higher ceiling costs nothing: the model still stops when it's done.

**How to tell you set it too low**

- **The log prints `[TrucyLLM·LLM] LLM: 输出被 max_tokens=… 截断（其中思考 X/Y）`** → it is truncated; raise the value as suggested (when reasoning dominates it also recommends starting at 8192)
- **The log prints `LLM: 正文为空…`** → relays sometimes lie with `finish_reason=stop`; raise max_tokens to 4096–8192 and retry first, and only then check model name / balance / content filtering
- Output stops mid-sentence, H3 stops at the third or fourth section, JSON lacks a closing brace → definitely truncated, just double it
- The quality layer reports "output too short (N characters), possibly truncated" → same fix
- A thinking model occasionally returns an empty string → suspect the budget being eaten by reasoning first (not a network problem), raise to 8192 and retest

Setting it too high costs only a little time and money (most providers bill actual generation, unused budget is free) and never hurts format or quality. When unsure, go higher.

### Control cheat sheet

| Control | Plain language | When to touch it |
|---|---|---|
| `n_ctx` | The model's workbench: skill text + image tokens + generation all share it | Raise it on "context exceeded", or shrink images / lower n_ctx |
| Thinking mode | Switch for thinking-style models: ON = better but slower | Keep ON for strict formats like H3 |
| Reasoning effort | Only active with thinking ON: xhigh slowest/best · medium balanced · low fastest | medium is plenty at IQ2 quantization |
| `n_gpu_layers` | How many layers live on the GPU: -1 = all, 0 = pure CPU | Lower it (e.g. 20) when VRAM overflows |
| `n_batch` | Prompt tokens processed per batch: bigger = faster, hungrier | Drop to 256 under VRAM pressure |
| KV cache K/V type | (Local GGUF only, llama.cpp) How precisely the KV cache is stored: q8_0 saves VRAM, often faster too | q8_0 for big models / long ctx; default 不指定 = llama.cpp's native f16 |
| Flash Attention | (Local GGUF only, llama.cpp) Faster attention when on; three-state so the default stays untouched | Try 开启; if the environment misbehaves, 关闭 |
| `temperature` | Higher = more divergence: 0.3 reproducible, 1.0 creative | See the task table above |
| `max_tokens` | Max tokens per reply; thinking also spends this budget | Raise it when the log says "输出被 max_tokens=… 截断" |
| `top_p` | Keep only the top-p probability mass each step (standard OpenAI field — works on local, LM Studio, and remote) | Qwen reference: 0.95 thinking / 0.80 non-thinking; 0 = not set |
| `top_k` | Keep only the top-k candidates each step (llama.cpp-native: local + LM Studio) | Qwen reference: 20; 0 = not set |
| `repeat_penalty` | >1 suppresses repetition loops (llama.cpp-native: local + LM Studio) | Try 1.05–1.15 when the model repeats itself; 1.0 = not set |
| `seed` | Fix the randomness for reproducible results (standard OpenAI field) | Fix it when A/B-testing prompt changes; 0 = not set (random) |
| Keep thinking | Keep the model's <think> block in the output (Local GGUF thinking models only) | When you want to inspect the reasoning; default off |
| Max image edge | How far images are shrunk before sending | 768/512 on small ctx to avoid token blowout |
| Unload after inference | Throws the model out of VRAM after inference (next inference reloads, slightly slower) | Enable before image gen/sampling needs the VRAM; no effect on remote brains |

## 📄 License
MIT License
