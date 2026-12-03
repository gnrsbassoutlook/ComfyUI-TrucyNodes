"""TrucyNodes 保存节点共用：同名冲突处理与编号递增。

规则与 ComfyUI 官方 SaveImage 保持一致：
    前缀_00001.png   前缀_00002.png   ...
即「同前缀 + 5 位编号 + 扩展名」。所有保存节点都通过这里决定最终文件名，
避免各节点各写一套、行为不一致。

两种模式：
    覆盖同名   —— 固定使用 00001，再次运行直接覆盖（保持老工作流行为）
    自动递增   —— 扫描目录里已有的最大编号，往后 +1，绝不覆盖
"""

import os
import re

CONFLICT_OVERWRITE = "覆盖同名"
CONFLICT_INCREMENT = "自动递增"
CONFLICT_OPTIONS = [CONFLICT_OVERWRITE, CONFLICT_INCREMENT]

_COUNTER_TAIL = re.compile(r"_(\d{5})$")


def normalize_dir(path, fallback=""):
    """清洗用户输入的路径：去掉 Windows「复制文件路径」带进来的双引号。"""
    text = str(path or "").replace('"', "").strip()
    return text or fallback


def split_counter(stem):
    """把 name_00007 拆成 (name, 7)；没有编号返回 (stem, 0)。"""
    match = _COUNTER_TAIL.search(stem)
    if match:
        return stem[: match.start()], int(match.group(1))
    return stem, 0


def scan_max_counter(directory, base, ext):
    """目录里 base_#####ext（也兼容官方 base_#####_ext）的最大编号。"""
    try:
        names = os.listdir(directory)
    except OSError:
        return 0
    pattern = re.compile(
        rf"^{re.escape(base)}_(\d{{5}})_?{re.escape(ext)}$", re.IGNORECASE
    )
    biggest = 0
    for name in names:
        match = pattern.match(name)
        if match:
            biggest = max(biggest, int(match.group(1)))
    return biggest


def next_free(directory, base, ext):
    """返回 (路径, 编号)：目录里不存在的下一个编号。"""
    os.makedirs(directory, exist_ok=True)
    counter = scan_max_counter(directory, base, ext) + 1
    while True:
        path = os.path.join(directory, f"{base}_{counter:05}{ext}")
        if not os.path.exists(path):
            return path, counter
        counter += 1


def resolve_save_path(directory, base, ext, on_conflict=CONFLICT_INCREMENT):
    """带编号的保存路径 -> (路径, 编号)。

    ext 需带点，例如 ".mp4"。
    """
    os.makedirs(directory, exist_ok=True)
    if on_conflict == CONFLICT_OVERWRITE:
        return os.path.join(directory, f"{base}_00001{ext}"), 1
    return next_free(directory, base, ext)


def resolve_plain_path(directory, base, ext, on_conflict=CONFLICT_OVERWRITE):
    """不带编号的保存路径（TXT 这类）。

    覆盖 -> base.ext；递增 -> base_00001.ext
    """
    os.makedirs(directory, exist_ok=True)
    if on_conflict == CONFLICT_OVERWRITE:
        return os.path.join(directory, f"{base}{ext}")
    return next_free(directory, base, ext)[0]


def resolve_batch_paths(
    directory, base, ext, count, on_conflict=CONFLICT_INCREMENT
):
    """一次运行多张图：覆盖模式从 00001 起覆盖，递增模式接在最大编号后面。"""
    os.makedirs(directory, exist_ok=True)
    if on_conflict == CONFLICT_OVERWRITE:
        start = 1
    else:
        start = scan_max_counter(directory, base, ext) + 1
    return [
        os.path.join(directory, f"{base}_{start + index:05}{ext}")
        for index in range(max(1, int(count)))
    ]


def place_file(src, dest_dir, on_conflict=CONFLICT_OVERWRITE):
    """把生成好的文件放到目标目录，按模式决定是否覆盖。

    覆盖 -> 用「去掉编号后的前缀_00001」固定名，重复运行覆盖同一个文件
    递增 -> 在目标目录里找下一个空编号
    """
    os.makedirs(dest_dir, exist_ok=True)
    stem, ext = os.path.splitext(os.path.basename(src))
    base, _ = split_counter(stem)
    if on_conflict == CONFLICT_OVERWRITE:
        dest = os.path.join(dest_dir, f"{base}_00001{ext}")
    else:
        dest = next_free(dest_dir, base, ext)[0]
    if os.path.normcase(os.path.abspath(src)) != os.path.normcase(os.path.abspath(dest)):
        import shutil

        shutil.copy2(src, dest)
        return dest
    return src
