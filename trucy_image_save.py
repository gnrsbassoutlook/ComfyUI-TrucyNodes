"""Trucy Image Save —— 自定义路径 + 格式（png/jpg/webp）+ 同名处理。

对标 LayerStyle 的 SaveImagePlus，但方向反过来：
- 同目录多跑几次要「覆盖同名」还是「自动递增」，由用户选
- 默认递增，绝不静默覆盖已有图片
- 自定义路径不在 ComfyUI output 下时，自动生成一张 temp 预览给前端
"""

import json
import os
import uuid

import folder_paths
import numpy as np
import torch
from PIL import Image
from PIL.PngImagePlugin import PngInfo

try:
    from .trucy_save_utils import (
        CONFLICT_INCREMENT,
        CONFLICT_OPTIONS,
        CONFLICT_OVERWRITE,
        normalize_dir,
        resolve_batch_paths,
    )
except ImportError:
    from trucy_save_utils import (
        CONFLICT_INCREMENT,
        CONFLICT_OPTIONS,
        CONFLICT_OVERWRITE,
        normalize_dir,
        resolve_batch_paths,
    )


class TrucyImageSave:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),
                "filename_prefix": ("STRING", {"default": "TrucyImage"}),
                # 空 = 用 ComfyUI 的 output 目录
                "directory_path": ("STRING", {"default": ""}),
                "format": (["png", "jpg", "webp"], {"default": "png"}),
                # png 用它换算压缩级别（100-质量)/10；jpg/webp 直接当质量
                "quality": ("INT", {"default": 90, "min": 10, "max": 100, "step": 1}),
                "embed_metadata": ("BOOLEAN", {"default": True}),
                "preview": ("BOOLEAN", {"default": True}),
            },
            "optional": {
                "on_conflict": (CONFLICT_OPTIONS, {"default": CONFLICT_INCREMENT}),
            },
            "hidden": {
                "prompt": "PROMPT",
                "extra_pnginfo": "EXTRA_PNGINFO",
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("saved_path",)
    OUTPUT_NODE = True
    FUNCTION = "save_images"
    CATEGORY = "TrucyNodes/Image"

    @staticmethod
    def _metadata(prompt, extra_pnginfo):
        info = {}
        if prompt is not None:
            info["prompt"] = json.dumps(prompt, ensure_ascii=False)
        for key, value in (extra_pnginfo or {}).items():
            try:
                info[key] = json.dumps(value, ensure_ascii=False)
            except Exception:
                continue
        return info

    def save_images(
        self,
        images,
        filename_prefix,
        directory_path,
        format,
        quality,
        embed_metadata,
        preview,
        on_conflict=CONFLICT_INCREMENT,
        prompt=None,
        extra_pnginfo=None,
    ):
        if images is None or len(images) == 0:
            return {"ui": {"text": ["⚠️ 没有收到图片"]}, "result": ("",)}

        output_dir = folder_paths.get_output_directory()
        custom = normalize_dir(directory_path)
        filename_prefix = str(filename_prefix or "").strip() or "TrucyImage"
        target_dir = custom or output_dir
        try:
            os.makedirs(target_dir, exist_ok=True)
        except Exception as exc:
            print(f"[TrucyImageSave] 自定义路径不可用（{exc}），改用 output 目录")
            target_dir = output_dir

        # 前缀允许带子目录（folder_paths 会处理），同时取出标准化的文件名
        full_folder, base_name, _counter, subfolder, _prefix = (
            folder_paths.get_save_image_path(filename_prefix, target_dir)
        )
        os.makedirs(full_folder, exist_ok=True)

        ext = f".{format}"
        paths = resolve_batch_paths(
            full_folder, base_name, ext, len(images), on_conflict
        )

        meta = self._metadata(prompt, extra_pnginfo) if embed_metadata else {}
        saved = []
        preview_entries = []
        temp_dir = folder_paths.get_temp_directory()
        try:
            is_in_output = os.path.normcase(
                os.path.commonpath(
                    [os.path.abspath(full_folder), os.path.abspath(output_dir)]
                )
            ) == os.path.normcase(os.path.abspath(output_dir))
        except ValueError:
            # 不同盘符时 commonpath 会抛 ValueError
            is_in_output = False

        for index, image in enumerate(images):
            array = 255.0 * image.cpu().numpy()
            img = Image.fromarray(np.clip(array, 0, 255).astype(np.uint8))
            path = paths[index]

            if format == "png":
                kwargs = {"compress_level": max(0, min(9, (100 - int(quality)) // 10))}
                if meta:
                    png_info = PngInfo()
                    for key, value in meta.items():
                        png_info.add_text(key, value)
                    kwargs["pnginfo"] = png_info
                img.save(path, **kwargs)
            elif format == "jpg":
                if img.mode != "RGB":
                    img = img.convert("RGB")
                # Pillow 10.x 里 subsampling=0（4:4:4 最高质量）与 optimize=True 同时使用
                # 会抛 "broken data stream when writing image file"，所以两者不并存。
                try:
                    img.save(path, quality=int(quality), subsampling=0)
                except OSError:
                    img.save(path, quality=int(quality))
            else:
                if img.mode not in ("RGB", "RGBA"):
                    img = img.convert("RGB")
                img.save(path, quality=int(quality), method=4)

            saved.append(path)
            print(f"[TrucyImageSave] 已保存：{path}")

            if preview:
                if is_in_output:
                    preview_entries.append(
                        {
                            "filename": os.path.basename(path),
                            "subfolder": subfolder,
                            "type": "output",
                        }
                    )
                else:
                    # 自定义路径前端取不到，另存一张进 temp 用于预览
                    try:
                        os.makedirs(temp_dir, exist_ok=True)
                        name = f"trucy_preview_{uuid.uuid4().hex}.png"
                        img.save(os.path.join(temp_dir, name))
                        preview_entries.append(
                            {"filename": name, "subfolder": "", "type": "temp"}
                        )
                    except Exception as exc:
                        print(f"[TrucyImageSave] 预览图生成失败：{exc}")

        text = "\n".join(saved)
        return {
            "ui": {"images": preview_entries, "text": [text]},
            "result": (text,),
        }


NODE_CLASS_MAPPINGS = {
    "TrucyImageSave": TrucyImageSave,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "TrucyImageSave": "Image Save (Trucy)",
}
