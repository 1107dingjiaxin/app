import { useEffect, useRef, useState } from "react";
import type { AnnotationBox, ImageMeta } from "../types";
import "./AnnotationCanvas.css";

interface AnnotationCanvasProps {
  image: ImageMeta;
  initialBoxes?: AnnotationBox[];
  autoBoxes?: AnnotationBox[];
  onBoxesChange?: (boxes: AnnotationBox[]) => void;
}

interface BoxRect {
  id: string;
  x: number;
  y: number;
  width: number;
  height: number;
  classId: number;
}

export default function AnnotationCanvas({
  image,
  initialBoxes = [],
  autoBoxes = [],
  onBoxesChange,
}: AnnotationCanvasProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const imageRef = useRef<HTMLImageElement>(null);
  const [imageLoaded, setImageLoaded] = useState(false);
  const [imageSize, setImageSize] = useState({ width: 0, height: 0 });
  const [displaySize, setDisplaySize] = useState({ width: 0, height: 0 });
  const [boxes, setBoxes] = useState<BoxRect[]>([]);
  const [autoRects, setAutoRects] = useState<BoxRect[]>([]);
  const [selectedClassId, setSelectedClassId] = useState(0);
  const [isDrawing, setIsDrawing] = useState(false);
  const [drawStart, setDrawStart] = useState<{ x: number; y: number } | null>(null);
  const [currentBox, setCurrentBox] = useState<BoxRect | null>(null);
  const [selectedBoxId, setSelectedBoxId] = useState<string | null>(null);

  // 初始化：将YOLO格式的boxes转换为像素坐标的BoxRect
  useEffect(() => {
    if (!imageLoaded || !imageSize.width || !imageSize.height) return;

    const yoloToRect = (box: AnnotationBox, idx: number, prefix: string = "box"): BoxRect => {
      const x = (box.x_center - box.width / 2) * imageSize.width;
      const y = (box.y_center - box.height / 2) * imageSize.height;
      const w = box.width * imageSize.width;
      const h = box.height * imageSize.height;
      return {
        id: `${prefix}-${idx}`,
        x: Math.max(0, Math.min(x, imageSize.width - w)),
        y: Math.max(0, Math.min(y, imageSize.height - h)),
        width: Math.max(10, Math.min(w, imageSize.width)),
        height: Math.max(10, Math.min(h, imageSize.height)),
        classId: box.class_id,
      };
    };

    const rects = initialBoxes.map((box, idx) => yoloToRect(box, idx, "manual"));
    setBoxes(rects);

    const autoRects = autoBoxes.map((box, idx) => yoloToRect(box, idx, "auto"));
    setAutoRects(autoRects);
  }, [initialBoxes, autoBoxes, imageLoaded, imageSize]);

  // 计算图片显示尺寸
  useEffect(() => {
    if (!imageRef.current || !imageLoaded) return;

    const updateDisplaySize = () => {
      if (imageRef.current) {
        const rect = imageRef.current.getBoundingClientRect();
        setDisplaySize({ width: rect.width, height: rect.height });
      }
    };

    updateDisplaySize();
    window.addEventListener("resize", updateDisplaySize);
    return () => window.removeEventListener("resize", updateDisplaySize);
  }, [imageLoaded]);

  const handleImageLoad = (e: React.SyntheticEvent<HTMLImageElement>) => {
    const img = e.currentTarget;
    setImageSize({ width: img.naturalWidth, height: img.naturalHeight });
    setImageLoaded(true);
  };

  // 将屏幕坐标转换为图片坐标
  const screenToImage = (screenX: number, screenY: number) => {
    if (!imageRef.current || !imageSize.width || !imageSize.height) {
      return { x: 0, y: 0 };
    }
    const rect = imageRef.current.getBoundingClientRect();
    const scaleX = imageSize.width / rect.width;
    const scaleY = imageSize.height / rect.height;
    const x = (screenX - rect.left) * scaleX;
    const y = (screenY - rect.top) * scaleY;
    return { x, y };
  };

  // 将图片坐标转换为屏幕坐标
  const imageToScreen = (imageX: number, imageY: number) => {
    if (!imageRef.current || !imageSize.width || !imageSize.height) {
      return { x: 0, y: 0 };
    }
    const rect = imageRef.current.getBoundingClientRect();
    const scaleX = rect.width / imageSize.width;
    const scaleY = rect.height / imageSize.height;
    return {
      x: imageX * scaleX,
      y: imageY * scaleY,
    };
  };

  const handleMouseDown = (e: React.MouseEvent) => {
    if (e.button !== 0) return; // 只处理左键
    const { x, y } = screenToImage(e.clientX, e.clientY);
    setIsDrawing(true);
    setDrawStart({ x, y });
    setSelectedBoxId(null);
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!isDrawing || !drawStart) return;

    const { x, y } = screenToImage(e.clientX, e.clientY);
    const width = Math.abs(x - drawStart.x);
    const height = Math.abs(y - drawStart.y);
    const minX = Math.min(drawStart.x, x);
    const minY = Math.min(drawStart.y, y);

    if (width > 5 && height > 5) {
      setCurrentBox({
        id: "temp",
        x: Math.max(0, Math.min(minX, imageSize.width - width)),
        y: Math.max(0, Math.min(minY, imageSize.height - height)),
        width: Math.max(10, Math.min(width, imageSize.width)),
        height: Math.max(10, Math.min(height, imageSize.height)),
        classId: selectedClassId,
      });
    }
  };

  const handleMouseUp = () => {
    if (!isDrawing || !drawStart || !currentBox) {
      setIsDrawing(false);
      setDrawStart(null);
      setCurrentBox(null);
      return;
    }

    const newBox: BoxRect = {
      ...currentBox,
      id: `box-${Date.now()}`,
    };

    setBoxes((prev) => [...prev, newBox]);
    setIsDrawing(false);
    setDrawStart(null);
    setCurrentBox(null);

    // 通知父组件
    const yoloBoxes = convertToYoloFormat([...boxes, newBox]);
    onBoxesChange?.(yoloBoxes);
  };

  // 将BoxRect转换为YOLO格式
  const convertToYoloFormat = (rects: BoxRect[]): AnnotationBox[] => {
    return rects.map((rect) => ({
      class_id: rect.classId,
      x_center: (rect.x + rect.width / 2) / imageSize.width,
      y_center: (rect.y + rect.height / 2) / imageSize.height,
      width: rect.width / imageSize.width,
      height: rect.height / imageSize.height,
    }));
  };

  const handleBoxClick = (boxId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    setSelectedBoxId(boxId);
  };

  const handleDeleteBox = (boxId: string, e?: React.MouseEvent) => {
    if (e) {
      e.stopPropagation();
      e.preventDefault();
    }
    const newBoxes = boxes.filter((b) => b.id !== boxId);
    setBoxes(newBoxes);
    setSelectedBoxId(null);
    if (imageSize.width > 0 && imageSize.height > 0) {
      const yoloBoxes = convertToYoloFormat(newBoxes);
      onBoxesChange?.(yoloBoxes);
    }
  };

  const handleChangeClass = (boxId: string, newClassId: number) => {
    const newBoxes = boxes.map((b) => (b.id === boxId ? { ...b, classId: newClassId } : b));
    setBoxes(newBoxes);
    const yoloBoxes = convertToYoloFormat(newBoxes);
    onBoxesChange?.(yoloBoxes);
  };

  const imageUrl = `/api/v1/images/${encodeURIComponent(image.filename)}/file`;

  return (
    <div className="annotation-canvas">
      <div className="annotation-canvas__toolbar">
        <label>
          选择类别:
          <select
            value={selectedClassId}
            onChange={(e) => setSelectedClassId(Number(e.target.value))}
          >
            {Array.from({ length: 20 }, (_, i) => (
              <option key={i} value={i}>
                类别 {i}
              </option>
            ))}
          </select>
        </label>
        <span className="annotation-canvas__hint">在图片上拖拽鼠标画框</span>
      </div>

      <div
        ref={containerRef}
        className="annotation-canvas__container"
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseUp}
      >
        <img
          ref={imageRef}
          src={imageUrl}
          alt={image.filename}
          onLoad={handleImageLoad}
          className="annotation-canvas__image"
          draggable={false}
        />

        {imageLoaded && (
          <div className="annotation-canvas__overlay">
            {/* 已保存的框 */}
            {boxes.map((box) => {
              const screen = imageToScreen(box.x, box.y);
              const screenW = (box.width / imageSize.width) * displaySize.width;
              const screenH = (box.height / imageSize.height) * displaySize.height;
              const isSelected = selectedBoxId === box.id;

              return (
                <div
                  key={box.id}
                  className={`annotation-canvas__box ${isSelected ? "selected" : ""}`}
                  style={{
                    left: `${screen.x}px`,
                    top: `${screen.y}px`,
                    width: `${screenW}px`,
                    height: `${screenH}px`,
                  }}
                  onClick={(e) => handleBoxClick(box.id, e)}
                >
                  <span className="annotation-canvas__box-label">类别 {box.classId}</span>
                  {isSelected && (
                    <div className="annotation-canvas__box-controls">
                      <select
                        value={box.classId}
                        onChange={(e) => handleChangeClass(box.id, Number(e.target.value))}
                        onClick={(e) => e.stopPropagation()}
                      >
                        {Array.from({ length: 20 }, (_, i) => (
                          <option key={i} value={i}>
                            类别 {i}
                          </option>
                        ))}
                      </select>
                      <button
                        type="button"
                        onClick={(e) => handleDeleteBox(box.id, e)}
                      >
                        删除
                      </button>
                    </div>
                  )}
                </div>
              );
            })}

            {/* 自动标注的框（只读显示） */}
            {autoRects.map((box) => {
              const screen = imageToScreen(box.x, box.y);
              const screenW = (box.width / imageSize.width) * displaySize.width;
              const screenH = (box.height / imageSize.height) * displaySize.height;

              return (
                <div
                  key={box.id}
                  className="annotation-canvas__box annotation-canvas__box--auto"
                  style={{
                    left: `${screen.x}px`,
                    top: `${screen.y}px`,
                    width: `${screenW}px`,
                    height: `${screenH}px`,
                  }}
                >
                  <span className="annotation-canvas__box-label">自动: 类别 {box.classId}</span>
                </div>
              );
            })}

            {/* 正在绘制的框 */}
            {currentBox && (
              <div
                className="annotation-canvas__box drawing"
                style={{
                  left: `${imageToScreen(currentBox.x, currentBox.y).x}px`,
                  top: `${imageToScreen(currentBox.x, currentBox.y).y}px`,
                  width: `${(currentBox.width / imageSize.width) * displaySize.width}px`,
                  height: `${(currentBox.height / imageSize.height) * displaySize.height}px`,
                }}
              >
                <span className="annotation-canvas__box-label">类别 {currentBox.classId}</span>
              </div>
            )}
          </div>
        )}
      </div>

      <div className="annotation-canvas__info">
        <p>已标注 {boxes.length} 个目标</p>
        {imageSize.width > 0 && (
          <p>
            图片尺寸: {imageSize.width} × {imageSize.height}
          </p>
        )}
      </div>
    </div>
  );
}

