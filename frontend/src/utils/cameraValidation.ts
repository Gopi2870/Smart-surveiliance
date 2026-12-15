export function isValidCameraSource(source: string): boolean {
  const trimmed = source.trim();
  if (!trimmed) return false;
  if (/^\d+$/.test(trimmed)) return true;
  return /^(rtsp|rtsps|http|https):\/\/.+/i.test(trimmed);
}
