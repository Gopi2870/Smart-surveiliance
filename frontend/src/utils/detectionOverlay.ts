export interface DetectionBox {
  label: string;
  confidence: number;
  bbox: [number, number, number, number];
}

export function formatDetectionLabel(det: DetectionBox): string {
  const pct = Math.round(det.confidence * 100);
  return `${det.label} (${pct}%)`;
}

export function getDetectionColor(label: string): string {
  const normalized = label.toLowerCase();
  if (normalized === 'gun' || normalized === 'knife' || normalized === 'fire') {
    return '#ef4444';
  }
  if (normalized === 'person') {
    return '#3b82f6';
  }
  return '#10b981';
}
