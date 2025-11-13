import argparse
import sys
from pathlib import Path
from typing import Iterable

import requests


def discover_images(images_dir: Path, extensions: Iterable[str]) -> list[Path]:
    files = []
    for ext in extensions:
        files.extend(images_dir.rglob(f"*.{ext.lstrip('.')}"))
    return sorted(files)


def register_image(api_base: str, image_path: Path, root_dir: Path) -> None:
    payload = {
        "filename": str(image_path.relative_to(root_dir)),
        "width": None,
        "height": None,
    }
    response = requests.post(f"{api_base}/images", json=payload, timeout=10)
    if response.status_code == 201:
        print(f"[OK] 注册：{payload['filename']}")
    elif response.status_code == 409:
        print(f"[SKIP] 已存在：{payload['filename']}")
    else:
        print(f"[ERROR] {payload['filename']}: {response.status_code} {response.text}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="批量将图片注册到后端数据库")
    parser.add_argument(
        "--api",
        default="http://127.0.0.1:8000/api/v1",
        help="后端 API 基地址",
    )
    parser.add_argument(
        "--images-dir",
        default="backend/data/images",
        help="图片根目录（相对于项目根目录）",
    )
    parser.add_argument(
        "--extensions",
        default="jpg,jpeg,png",
        help="图片扩展名，以逗号分隔",
    )
    args = parser.parse_args()

    api_base = args.api.rstrip("/")
    images_dir = Path(args.images_dir)
    if not images_dir.exists():
        print(f"找不到图片目录：{images_dir}")
        sys.exit(1)

    extensions = [item.strip() for item in args.extensions.split(",") if item.strip()]
    files = discover_images(images_dir, extensions)
    if not files:
        print("未发现可注册的图片文件")
        sys.exit(0)

    for image_path in files:
        register_image(api_base, image_path, images_dir)

