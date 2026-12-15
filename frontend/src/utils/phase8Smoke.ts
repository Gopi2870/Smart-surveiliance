import { formatDetectionLabel, getDetectionColor } from '../detectionOverlay';
import { getCameraGridColumns } from '../gridLayout';
import { isValidCameraSource } from '../cameraValidation';
import { formatUnreadCount } from '../notificationFormatters';
import { getAriaStatusLabel } from '../a11y';

export function runPhase8SmokeChecks(): boolean {
  const labelOk = formatDetectionLabel({ label: 'person', confidence: 0.9, bbox: [0, 0, 10, 10] }) === 'person (90%)';
  const colorOk = getDetectionColor('gun') === '#ef4444';
  const gridOk = getCameraGridColumns(4) === 2;
  const camOk = isValidCameraSource('rtsp://192.168.1.5/stream');
  const notifOk = formatUnreadCount(120) === '99+';
  const a11yOk = getAriaStatusLabel(true, 'Cam 1') === 'Cam 1 is online';
  return labelOk && colorOk && gridOk && camOk && notifOk && a11yOk;
}
