import shutil
import tempfile
import zipfile
from pathlib import Path
from typing import Optional

from ..core.config import settings


def export_auto_annotations() -> Path:
    """
    将自动标注的结果（图片+标注文件）打包成zip文件
    返回临时zip文件路径
    """
    auto_dir = Path(settings.auto_annotation_dir)
    images_dir = Path(settings.images_dir)
    
    if not auto_dir.exists():
        raise FileNotFoundError("自动标注目录不存在，请先执行自动标注")
    
    # 获取所有自动标注的txt文件
    txt_files = list(auto_dir.glob("*.txt"))
    if not txt_files:
        raise ValueError("没有找到自动标注文件")
    
    # 创建临时zip文件
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".zip")
    temp_path = Path(temp_file.name)
    temp_file.close()
    
    with zipfile.ZipFile(temp_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for txt_file in txt_files:
            # 添加标注文件
            zipf.write(txt_file, f"annotations/{txt_file.name}")
            
            # 查找对应的图片文件
            stem = txt_file.stem
            # 尝试常见图片扩展名
            for ext in [".jpg", ".jpeg", ".png", ".bmp"]:
                image_path = images_dir / f"{stem}{ext}"
                if image_path.exists():
                    zipf.write(image_path, f"images/{image_path.name}")
                    break
    
    return temp_path


def cleanup_temp_file(file_path: Path) -> None:
    """清理临时文件"""
    try:
        if file_path.exists():
            file_path.unlink()
    except Exception:
        pass

