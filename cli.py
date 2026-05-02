import sys
import os
import re
from pathlib import Path
from typing import Optional, List

from utils import (
    is_image_file,
    parse_size,
    get_output_path,
    OPERATION_ALIASES,
)
from operations import (
    apply_operations,
    FORMAT_ALIASES,
)


def process_single(input_path: str, target_format: str, operations: List[str], size_spec=None):
    output_ext = FORMAT_ALIASES.get(target_format, target_format)
    output_dir = str(Path(input_path).parent)
    output_path = get_output_path(input_path, output_dir, output_ext)

    apply_operations(input_path, output_path, operations, size_spec, target_format)

    print(f"-> {output_path}")


def process_batch(target_format: str, operations: List[str], size_spec=None, output_folder: Optional[str] = None):
    if output_folder is None:
        base_name = "out"
        counter = 0
        while True:
            candidate = Path.cwd() / f"{base_name}-{counter}"
            if not candidate.exists():
                output_folder = str(candidate)
                break
            counter += 1
    else:
        candidate = Path(output_folder)
        if candidate.exists():
            counter = 0
            while True:
                new_candidate = Path(f"{output_folder}-{counter}")
                if not new_candidate.exists():
                    output_folder = str(new_candidate)
                    break
                counter += 1

    output_ext = FORMAT_ALIASES.get(target_format, target_format)
    output_path = Path(output_folder)
    output_path.mkdir(parents=True, exist_ok=True)

    image_files = [f for f in os.listdir('.') if is_image_file(f)]
    total = len(image_files)

    for idx, img_file in enumerate(image_files, 1):
        out_file = get_output_path(img_file, output_folder, output_ext)
        apply_operations(img_file, out_file, operations, size_spec, target_format)
        print(f"\r[{idx}/{total}] {img_file}", end='', flush=True)

    print(f"\r[{total}/{total}] {output_folder}")


def parse_args():
    if len(sys.argv) < 2:
        print("用法: im <格式> [操作] [尺寸] [输入文件]")
        print("示例: im png 右旋 800 photo.jpg")
        print("      im webp 批 800")
        print("      im gif 动画 1.gif")
        print("      im jpg 批 800x600！")
        sys.exit(1)

    args = sys.argv[1:]
    target_format = args[0].lower()
    remaining = args[1:]

    if target_format not in FORMAT_ALIASES:
        print(f"不支持的格式: {target_format}")
        sys.exit(1)

    operations = []
    size_spec = None
    input_file = None
    is_batch = False
    batch_output_folder = None
    pending_stretch = False

    i = 0
    while i < len(remaining):
        arg = remaining[i]
        if pending_stretch:
            m = re.match(r'^(\d+)x(\d+)$', arg)
            if m:
                w = int(m.group(1))
                h = int(m.group(2))
                size_spec = ('stretch', (w, h))
                pending_stretch = False
                i += 1
                continue

        if arg in OPERATION_ALIASES:
            op = OPERATION_ALIASES[arg]
            if op == 'batch':
                is_batch = True
            elif op == 'stretch':
                pending_stretch = True
            else:
                operations.append(op)
        elif arg in FORMAT_ALIASES:
            pass
        elif arg == 'png' or arg == 'webp' or arg == 'jpeg' or arg == 'jpg':
            pass
        else:
            parsed = parse_size(arg)
            if parsed:
                size_spec = parsed
            elif is_image_file(arg):
                input_file = arg
            else:
                if is_batch and batch_output_folder is None and not parse_size(arg):
                    batch_output_folder = arg
        i += 1

    return target_format, operations, size_spec, input_file, is_batch, batch_output_folder


def main():
    try:
        target_format, operations, size_spec, input_file, is_batch, batch_output_folder = parse_args()
        if is_batch:
            process_batch(target_format, operations, size_spec, batch_output_folder)
        elif input_file:
            process_single(input_file, target_format, operations, size_spec)
        else:
            print("错误: 请指定输入文件或使用批量模式")
            sys.exit(1)
    except KeyboardInterrupt:
        print()
        sys.exit(0)


if __name__ == '__main__':
    main()
