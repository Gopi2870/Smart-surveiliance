export function getCameraGridColumns(cameraCount: number): number {
  if (cameraCount <= 1) return 1;
  if (cameraCount <= 4) return 2;
  if (cameraCount <= 9) return 3;
  return 4;
}
