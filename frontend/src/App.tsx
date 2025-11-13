import { useEffect, useState } from "react";
import AutoAnnotation from "./components/AutoAnnotation";
import ImageList from "./components/ImageList";
import ImageUploader from "./components/ImageUploader";
import ManualAnnotationForm from "./components/ManualAnnotationForm";
import { fetchImages } from "./services/api";
import type { ImageMeta } from "./types";

function App() {
  const [images, setImages] = useState<ImageMeta[]>([]);
  const [selectedImage, setSelectedImage] = useState<ImageMeta | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadImages = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await fetchImages();
      setImages(data);
      if (data.length && !selectedImage) {
        setSelectedImage(data[0]);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "未知错误");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadImages();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="app">
      <header className="app__header">
        <h1>YOLO 数据集智能标注（MVP）</h1>
        <button type="button" onClick={loadImages} disabled={isLoading}>
          {isLoading ? "刷新中..." : "刷新列表"}
        </button>
      </header>

      {error && <div className="app__error">加载失败：{error}</div>}

      <main className="app__main">
        <section className="app__sidebar">
          <ImageUploader
            onUploaded={(image) => {
              setImages((prev) => [image, ...prev]);
              setSelectedImage((current) => current ?? image);
            }}
          />
          <AutoAnnotation onSuccess={loadImages} />
          <ImageList
            images={images}
            selectedImage={selectedImage}
            onSelect={setSelectedImage}
            onDeleted={(imageId) => {
              setImages((prev) => prev.filter((img) => img.id !== imageId));
              if (selectedImage?.id === imageId) {
                setSelectedImage(null);
              }
            }}
          />
        </section>

        <section className="app__content">
          {selectedImage ? (
            <ManualAnnotationForm image={selectedImage} onSuccess={loadImages} />
          ) : (
            <div className="app__empty">请选择一张图片开始标注</div>
          )}
        </section>
      </main>
    </div>
  );
}

export default App;

