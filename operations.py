import os
import shutil
from pathlib import Path

# 配置 PATH 指向 vips/bin
VIPS_BIN = Path(__file__).parent / "vips" / "bin"
os.environ["PATH"] = str(VIPS_BIN) + os.pathsep + os.environ.get("PATH", "")

import pyvips


FORMAT_ALIASES = {
    'png': 'png',
    'jpg': 'jpeg',
    'jpeg': 'jpeg',
    'webp': 'webp',
    'avif': 'avif',
    'heic': 'avif',
    'heif': 'avif',
    'tiff': 'tiff',
    'tif': 'tiff',
    'gif': 'gif',
    'bmp': 'bmp',
}


def apply_operations(input_path: str, output_path: str, operations: list, size_spec=None, target_format=None):
    keep_animation = 'keep_animation' in operations
    actual_ops = [op for op in operations if op not in ['keep_animation']]

    input_ext = Path(input_path).suffix.lower()
    output_ext = Path(output_path).suffix.lower()

    # 如果是 GIF 动画转 GIF，直接复制
    if keep_animation and input_ext == '.gif' and output_ext == '.gif':
        shutil.copy2(input_path, output_path)
        return
    elif input_ext == '.gif' and output_ext == '.gif':
        shutil.copy2(input_path, output_path)
        return

    # 加载图片
    image = pyvips.Image.new_from_file(input_path)

    # 应用操作
    for op in actual_ops:
        if op == 'rot_right':
            image = image.rot90()
        elif op == 'rot_left':
            image = image.rot270()
        elif op == 'flip_h':
            image = image.fliphor()
        elif op == 'flip_v':
            image = image.flipver()

    # 应用尺寸
    if size_spec:
        size_type, size_value = size_spec
        orig_w, orig_h = image.width, image.height

        if size_type == 'width':
            scale = size_value / orig_w
            image = image.resize(scale)
        elif size_type == 'height':
            scale = size_value / orig_h
            image = image.resize(scale)
        elif size_type == 'box':
            target_w, target_h = size_value
            scale_w = target_w / orig_w
            scale_h = target_h / orig_h
            scale = min(scale_w, scale_h)
            image = image.resize(scale)
        elif size_type == 'stretch':
            target_w, target_h = size_value
            scale_w = target_w / orig_w
            scale_h = target_h / orig_h
            image = image.resize(scale_w, vscale=scale_h)

    # 保存
    image.write_to_file(output_path)
