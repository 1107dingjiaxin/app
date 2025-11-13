import { useState } from "react";
import { deleteImage } from "../services/api";
import type { ImageMeta } from "../types";
import "./ImageList.css";

interface ImageListProps {
  images: ImageMeta[];
  selectedImage: ImageMeta | null;
  onSelect: (image: ImageMeta) => void;
  onDeleted?: (imageId: number) => void;
}

const statusLabel: Record<ImageMeta["status"], string> = {
  pending: "待标注",
  manual: "已有人标注",
  auto: "自动标注",
  reviewed: "已复核"
};

function ImageList({ images, selectedImage, onSelect, onDeleted }: ImageListProps) {
  const [deletingIds, setDeletingIds] = useState<Set<number>>(new Set());

  const handleDelete = async (e: React.MouseEvent, imageId: number) => {
    e.stopPropagation();
    if (!confirm("确定要删除这张图片及其所有标注吗？")) {
      return;
    }

    setDeletingIds((prev) => new Set(prev).add(imageId));
    try {
      await deleteImage(imageId);
      onDeleted?.(imageId);
    } catch (err) {
      alert(err instanceof Error ? err.message : "删除失败");
    } finally {
      setDeletingIds((prev) => {
        const next = new Set(prev);
        next.delete(imageId);
        return next;
      });
    }
  };

  if (!images.length) {
    return <div className="image-list__empty">暂无图片，请先上传图片</div>;
  }

  return (
    <ul className="image-list">
      {images.map((image) => (
        <li
          key={image.id}
          className={`image-list__item ${
            selectedImage?.id === image.id ? "image-list__item--active" : ""
          }`}
          onClick={() => onSelect(image)}
        >
          <div className="image-list__content">
            <div className="image-list__filename">{image.filename}</div>
            <div className="image-list__meta">
              <span className={`image-list__status image-list__status--${image.status}`}>
                {statusLabel[image.status]}
              </span>
              {typeof image.confidence === "number" && (
                <span className="image-list__confidence">
                  置信度 {Math.round(image.confidence * 100)}%
                </span>
              )}
            </div>
          </div>
          <button
            type="button"
            className="image-list__delete"
            onClick={(e) => handleDelete(e, image.id)}
            disabled={deletingIds.has(image.id)}
            title="删除图片"
          >
            {deletingIds.has(image.id) ? "删除中..." : "×"}
          </button>
        </li>
      ))}
    </ul>
  );
}

export default ImageList;

