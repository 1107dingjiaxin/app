import axios from "axios";

import type { AnnotationBox, ImageMeta } from "../types";

const client = axios.create({
  baseURL: "/api/v1",
  timeout: 15000
});

export async function fetchImages(): Promise<ImageMeta[]> {
  const response = await client.get<ImageMeta[]>("/images");
  return response.data;
}

export async function uploadImage(file: File): Promise<ImageMeta> {
  const formData = new FormData();
  formData.append("file", file);
  const response = await client.post<ImageMeta>("/images/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" }
  });
  return response.data;
}

export async function getManualAnnotation(
  filename: string
): Promise<AnnotationBox[]> {
  const response = await client.get<AnnotationBox[]>(`/annotations/manual/${encodeURIComponent(filename)}`);
  return response.data;
}

export async function uploadManualAnnotation(
  imageFilename: string,
  annotations: AnnotationBox[]
): Promise<void> {
  await client.post("/annotations/manual", {
    image_filename: imageFilename,
    annotations
  });
}

export async function runAutoAnnotation(limit?: number): Promise<{ message: string; processed: number }> {
  const params = limit ? { limit } : {};
  const response = await client.post<{ message: string; processed: number }>(
    "/annotations/auto",
    null,
    { params }
  );
  return response.data;
}

export async function downloadAutoAnnotations(): Promise<Blob> {
  const response = await client.get("/annotations/auto/export", {
    responseType: "blob"
  });
  return response.data;
}

export async function deleteImage(imageId: number): Promise<void> {
  await client.delete(`/images/${imageId}`);
}

export async function getAutoAnnotation(
  filename: string
): Promise<AnnotationBox[]> {
  const response = await client.get<AnnotationBox[]>(`/annotations/auto/${encodeURIComponent(filename)}`);
  return response.data;
}

