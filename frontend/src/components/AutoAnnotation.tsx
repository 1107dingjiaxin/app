import { useState } from "react";
import { downloadAutoAnnotations, runAutoAnnotation } from "../services/api";
import "./AutoAnnotation.css";

interface AutoAnnotationProps {
  onSuccess?: () => void;
}

export default function AutoAnnotation({ onSuccess }: AutoAnnotationProps) {
  const [isRunning, setIsRunning] = useState(false);
  const [isDownloading, setIsDownloading] = useState(false);
  const [result, setResult] = useState<{ message: string; processed: number } | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleRun = async () => {
    setIsRunning(true);
    setError(null);
    setResult(null);
    try {
      const data = await runAutoAnnotation();
      setResult(data);
      onSuccess?.();
    } catch (err: any) {
      // 提取详细的错误信息
      let errorMessage = "自动标注失败";
      if (err?.response?.data?.detail) {
        errorMessage = err.response.data.detail;
      } else if (err?.message) {
        errorMessage = err.message;
      } else if (typeof err === "string") {
        errorMessage = err;
      }
      setError(errorMessage);
      console.error("自动标注错误:", err);
    } finally {
      setIsRunning(false);
    }
  };

  const handleDownload = async () => {
    setIsDownloading(true);
    setError(null);
    try {
      const blob = await downloadAutoAnnotations();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "auto_annotations.zip";
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setError(err instanceof Error ? err.message : "下载失败");
    } finally {
      setIsDownloading(false);
    }
  };

  return (
    <div className="auto-annotation">
      <h2>自动标注</h2>
      <div className="auto-annotation__actions">
        <button
          type="button"
          onClick={handleRun}
          disabled={isRunning}
          className="auto-annotation__button auto-annotation__button--primary"
        >
          {isRunning ? "标注中..." : "开始自动标注"}
        </button>
        <button
          type="button"
          onClick={handleDownload}
          disabled={isDownloading || !result}
          className="auto-annotation__button"
        >
          {isDownloading ? "下载中..." : "下载标注结果"}
        </button>
      </div>
      {error && <div className="auto-annotation__error">{error}</div>}
      {result && (
        <div className="auto-annotation__result">
          <p>{result.message}</p>
          <p>已处理图片数量: {result.processed}</p>
        </div>
      )}
    </div>
  );
}

