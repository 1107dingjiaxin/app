import { useEffect, useState } from "react";

import type { AnnotationBox, ImageMeta } from "../types";
import { getAutoAnnotation, getManualAnnotation, uploadManualAnnotation } from "../services/api";
import AnnotationCanvas from "./AnnotationCanvas";
import "./ManualAnnotationForm.css";

interface ManualAnnotationFormProps {
  image: ImageMeta;
  onSuccess?: () => void;
}

function ManualAnnotationForm({ image, onSuccess }: ManualAnnotationFormProps) {
  const [boxes, setBoxes] = useState<AnnotationBox[]>([]);
  const [autoBoxes, setAutoBoxes] = useState<AnnotationBox[]>([]);
  const [showAuto, setShowAuto] = useState(true);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  // 加载已有标注（手工和自动）
  useEffect(() => {
    const loadAnnotations = async () => {
      setIsLoading(true);
      try {
        const [manual, auto] = await Promise.all([
          getManualAnnotation(image.filename).catch(() => []),
          getAutoAnnotation(image.filename).catch(() => []),
        ]);
        setBoxes(manual);
        setAutoBoxes(auto);
      } catch (err) {
        console.error("加载标注失败:", err);
        setBoxes([]);
        setAutoBoxes([]);
      } finally {
        setIsLoading(false);
      }
    };
    loadAnnotations();
  }, [image.filename]);

  const handleBoxesChange = (newBoxes: AnnotationBox[]) => {
    setBoxes(newBoxes);
  };

  const handleSave = async () => {
    setIsSubmitting(true);
    setError(null);
    setMessage(null);

    try {
      await uploadManualAnnotation(image.filename, boxes);
      setMessage("标注保存成功，已同步到后端。");
      if (onSuccess) {
        onSuccess();
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "标注保存失败");
    } finally {
      setIsSubmitting(false);
    }
  };

  if (isLoading) {
    return (
      <div className="manual-form">
        <div className="manual-form__loading">加载中...</div>
      </div>
    );
  }

  return (
    <div className="manual-form">
      <div className="manual-form__header">
        <h2>当前图片：{image.filename}</h2>
        <button
          type="button"
          onClick={handleSave}
          disabled={isSubmitting}
          className="manual-form__save-button"
        >
          {isSubmitting ? "保存中..." : "保存标注"}
        </button>
      </div>

      <div className="manual-form__toolbar">
        <label>
          <input
            type="checkbox"
            checked={showAuto}
            onChange={(e) => setShowAuto(e.target.checked)}
          />
          显示自动标注 ({autoBoxes.length})
        </label>
      </div>

      <AnnotationCanvas
        image={image}
        initialBoxes={boxes}
        autoBoxes={showAuto ? autoBoxes : []}
        onBoxesChange={handleBoxesChange}
      />

      {error && <div className="manual-form__error">{error}</div>}
      {message && <div className="manual-form__success">{message}</div>}
    </div>
  );
}

export default ManualAnnotationForm;

