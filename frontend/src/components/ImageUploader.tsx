import { useState } from "react";

import { uploadImage } from "../services/api";
import type { ImageMeta } from "../types";
import "./ImageUploader.css";

interface ImageUploaderProps {
  onUploaded: (image: ImageMeta) => void;
  onBatchUploaded?: (images: ImageMeta[]) => void;
}

function ImageUploader({ onUploaded, onBatchUploaded }: ImageUploaderProps) {
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState({ current: 0, total: 0 });
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = async (event: React.ChangeEvent<HTMLInputElement>) => {
    if (!event.target.files || event.target.files.length === 0) {
      return;
    }

    const files = Array.from(event.target.files);
    setIsUploading(true);
    setError(null);
    setUploadProgress({ current: 0, total: files.length });

    const uploadedImages: ImageMeta[] = [];
    const errors: string[] = [];

    try {
      for (let i = 0; i < files.length; i++) {
        const file = files[i];
        setUploadProgress({ current: i + 1, total: files.length });
        try {
          const image = await uploadImage(file);
          uploadedImages.push(image);
          onUploaded(image);
        } catch (err) {
          const errorMsg = err instanceof Error ? err.message : "上传失败";
          errors.push(`${file.name}: ${errorMsg}`);
        }
      }

      if (errors.length > 0) {
        setError(`部分文件上传失败: ${errors.join("; ")}`);
      }

      if (uploadedImages.length > 0 && onBatchUploaded) {
        onBatchUploaded(uploadedImages);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "批量上传失败");
    } finally {
      setIsUploading(false);
      setUploadProgress({ current: 0, total: 0 });
      event.target.value = "";
    }
  };

  return (
    <div className="uploader">
      <label className="uploader__button">
        <input
          type="file"
          accept="image/*"
          multiple
          onChange={handleFileChange}
          disabled={isUploading}
          hidden
        />
        {isUploading
          ? `上传中... (${uploadProgress.current}/${uploadProgress.total})`
          : "上传图片（支持多选）"}
      </label>
      {isUploading && (
        <div className="uploader__progress">
          <progress value={uploadProgress.current} max={uploadProgress.total} />
        </div>
      )}
      {error && <div className="uploader__error">{error}</div>}
    </div>
  );
}

export default ImageUploader;

