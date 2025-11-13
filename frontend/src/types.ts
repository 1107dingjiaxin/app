export type ImageStatus = "pending" | "manual" | "auto" | "reviewed";

export interface ImageMeta {
  id: number;
  filename: string;
  width: number | null;
  height: number | null;
  status: ImageStatus;
  confidence: number | null;
}

export interface AnnotationBox {
  class_id: number;
  x_center: number;
  y_center: number;
  width: number;
  height: number;
}

