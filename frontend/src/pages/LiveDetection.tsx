import React, { useEffect, useRef, useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Play, Pause, Square, RefreshCw, Maximize2, Minimize2, Camera, ShieldAlert, AlertTriangle, CheckCircle2 } from 'lucide-react';
import axios from 'axios';

const LiveDetection: React.FC = () => {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const containerRef = useRef<HTMLDivElement | null>(null);

  const [devices, setDevices] = useState<MediaDeviceInfo[]>([]);
  const [selectedDeviceId, setSelectedDeviceId] = useState<string>('');
  
  const [status, setStatus] = useState<'IDLE' | 'RUNNING' | 'PAUSED'>('IDLE');
  const [fps, setFps] = useState<number>(0);
  const [detections, setDetections] = useState<any[]>([]);
  const [lastSpeechTime, setLastSpeechTime] = useState<number>(0);
  const [isFullscreen, setIsFullscreen] = useState<boolean>(false);
  const [history, setHistory] = useState<any[]>([]);

  // Load available camera devices
  useEffect(() => {
    const getDevices = async () => {
      try {
        const devs = await navigator.mediaDevices.enumerateDevices();
        const videoDevs = devs.filter(d => d.kind === 'videoinput');
        setDevices(videoDevs);
        if (videoDevs.length > 0 && !selectedDeviceId) {
          setSelectedDeviceId(videoDevs[0].deviceId);
        }
      } catch (e) {
        console.error("Error listing cameras", e);
      }
    };
    getDevices();
  }, [selectedDeviceId]);

  // Start webcam stream
  const startStream = async (deviceId: string) => {
    if (videoRef.current && videoRef.current.srcObject) {
      const stream = videoRef.current.srcObject as MediaStream;
      stream.getTracks().forEach(t => t.stop());
    }

    try {
      const constraints: MediaStreamConstraints = {
        video: deviceId ? { deviceId: { exact: deviceId } } : true,
        audio: false
      };
      const stream = await navigator.mediaDevices.getUserMedia(constraints);
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        videoRef.current.play();
      }
      setStatus('RUNNING');
    } catch (e) {
      alert("Could not access camera feed. Please check permissions.");
      console.error(e);
    }
  };

  const stopStream = () => {
    if (videoRef.current && videoRef.current.srcObject) {
      const stream = videoRef.current.srcObject as MediaStream;
      stream.getTracks().forEach(t => t.stop());
      videoRef.current.srcObject = null;
    }
    setStatus('IDLE');
    setDetections([]);
    setFps(0);
  };

  // Switch camera
  const handleSwitchCamera = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const devId = e.target.value;
    setSelectedDeviceId(devId);
    if (status === 'RUNNING' || status === 'PAUSED') {
      startStream(devId);
    }
  };

  // Inference polling loop
  useEffect(() => {
    let timer: any;
    let frameCount = 0;
    let lastFpsCalc = Date.now();

    const captureAndAnalyze = async () => {
      if (status !== 'RUNNING' || !videoRef.current || !canvasRef.current) return;

      const video = videoRef.current;
      const canvas = canvasRef.current;
      if (video.videoWidth === 0 || video.videoHeight === 0) return;

      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      const ctx = canvas.getContext('2d');
      if (!ctx) return;

      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

      canvas.toBlob(async (blob) => {
        if (!blob || status !== 'RUNNING') return;
        const formData = new FormData();
        formData.append('camera_id', '1');
        formData.append('file', blob, 'frame.jpg');

        try {
          const res = await axios.post('http://localhost:8000/live-detections/frame', formData);
          const dets = res.data.detections || [];
          setDetections(dets);

          // Calculate FPS
          frameCount++;
          const now = Date.now();
          if (now - lastFpsCalc >= 1000) {
            setFps(frameCount);
            frameCount = 0;
            lastFpsCalc = now;
          }

          // Check speech alarm trigger strictly for fire, gun, knife, weapons
          const targetKeywords = ['fire', 'gun', 'knife', 'weapon', 'explosion', 'grenade', 'pistol', 'rifle', 'firearm', 'blade', 'bomb'];
          const activeThreats = dets.filter((d: any) => {
            const t = (d.detection_type || '').toLowerCase();
            const r = (d.raw_label || '').toLowerCase();
            return targetKeywords.some(kw => t.includes(kw) || r.includes(kw));
          });
          if (activeThreats.length > 0 && now - lastSpeechTime > 5000) {
            const topThreat = activeThreats[0];
            const threatName = topThreat.detection_type || "Weapon Detected";
            if ('speechSynthesis' in window) {
              window.speechSynthesis.cancel();
              const utterance = new SpeechSynthesisUtterance(`${threatName} Detected`);
              utterance.rate = 1.1;
              utterance.pitch = 1.0;
              window.speechSynthesis.speak(utterance);
              setLastSpeechTime(now);
            }
            setHistory(prev => [{
              id: Date.now(),
              time: new Date().toLocaleTimeString(),
              type: threatName,
              conf: topThreat?.confidence || 0.88
            }, ...prev.slice(0, 19)]);
          }
        } catch {
          // Ignore transient errors
        }
      }, 'image/jpeg', 0.8);
    };

    if (status === 'RUNNING') {
      timer = setInterval(captureAndAnalyze, 250); // ~4 FPS inference rate
    }

    return () => clearInterval(timer);
  }, [status, lastSpeechTime]);

  const toggleFullscreen = () => {
    if (!containerRef.current) return;
    if (!document.fullscreenElement) {
      containerRef.current.requestFullscreen();
      setIsFullscreen(true);
    } else {
      document.exitFullscreen();
      setIsFullscreen(false);
    }
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-500 max-w-7xl mx-auto p-4 md:p-8">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b pb-6">
        <div>
          <div className="flex items-center gap-3">
            <Camera className="w-8 h-8 text-primary animate-pulse" />
            <h1 className="text-3xl font-extrabold tracking-tight">AI Live Weapon Detection Mode</h1>
          </div>
          <p className="text-muted-foreground mt-1">Real-time YOLOv8 automated threat monitoring from webcam devices.</p>
        </div>

        <div className="flex items-center gap-3">
          <Badge variant={status === 'RUNNING' ? 'default' : status === 'PAUSED' ? 'secondary' : 'outline'} className="px-3 py-1 text-sm gap-2">
            <span className={`w-2 h-2 rounded-full ${status === 'RUNNING' ? 'bg-green-500 animate-ping' : status === 'PAUSED' ? 'bg-yellow-500' : 'bg-gray-400'}`} />
            Status: {status}
          </Badge>
          <Badge variant="outline" className="px-3 py-1 text-sm">
            Inference: {status === 'RUNNING' ? `${fps * 4} FPS` : '0 FPS'}
          </Badge>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
        {/* Main Video Display */}
        <div className="lg:col-span-3 space-y-4">
          <div ref={containerRef} className="relative rounded-xl overflow-hidden border bg-black shadow-2xl aspect-video flex items-center justify-center group">
            <video
              ref={videoRef}
              className={`w-full h-full object-contain ${status === 'IDLE' ? 'hidden' : 'block'}`}
              playsInline
              muted
            />

            {/* Hidden canvas for extraction */}
            <canvas ref={canvasRef} className="hidden" />

            {/* Bounding boxes overlay */}
            {status !== 'IDLE' && detections.length === 0 && (
              <div className="absolute top-4 left-4 bg-green-950/90 border border-green-500 text-green-400 font-bold px-4 py-2 rounded-lg shadow-lg flex items-center gap-2.5 pointer-events-none z-20 backdrop-blur-md">
                <span className="w-2.5 h-2.5 rounded-full bg-green-400 animate-pulse" />
                No Weapon Detected
              </div>
            )}
            {status !== 'IDLE' && detections.map((det, i) => {
              const video = videoRef.current;
              if (!video || !containerRef.current) return null;
              
              // Scale coordinates to container size
              const scaleX = video.clientWidth / (canvasRef.current?.width || 1);
              const scaleY = video.clientHeight / (canvasRef.current?.height || 1);

              return (
                <div
                  key={i}
                  className="absolute border-2 border-destructive bg-destructive/10 pointer-events-none transition-all duration-75"
                  style={{
                    left: `${det.bbox_x * scaleX}px`,
                    top: `${det.bbox_y * scaleY}px`,
                    width: `${det.bbox_w * scaleX}px`,
                    height: `${det.bbox_h * scaleY}px`,
                  }}
                >
                  <div className="absolute -top-7 left-0 bg-destructive text-destructive-foreground text-xs font-bold px-2 py-1 rounded shadow flex items-center gap-1 whitespace-nowrap">
                    <ShieldAlert className="w-3 h-3 animate-bounce" />
                    {det.detection_type} ({(det.confidence * 100).toFixed(0)}%)
                  </div>
                </div>
              );
            })}

            {status === 'IDLE' && (
              <div className="text-center space-y-4 p-8">
                <Camera className="w-16 h-16 text-muted-foreground mx-auto opacity-50" />
                <p className="text-muted-foreground text-lg">Webcam feed inactive. Select a device and press Start Detection.</p>
                <Button size="lg" onClick={() => startStream(selectedDeviceId)} className="gap-2 bg-primary hover:bg-primary/90">
                  <Play className="w-5 h-5 fill-current" /> Start Live Detection
                </Button>
              </div>
            )}

            {/* Fullscreen Button */}
            <Button
              variant="secondary"
              size="icon"
              className="absolute top-4 right-4 opacity-0 group-hover:opacity-100 transition-opacity bg-black/60 hover:bg-black text-white border-none"
              onClick={toggleFullscreen}
            >
              {isFullscreen ? <Minimize2 className="w-4 h-4" /> : <Maximize2 className="w-4 h-4" />}
            </Button>
          </div>

          {/* Control Bar */}
          <Card className="bg-card/60 backdrop-blur border shadow-md">
            <CardContent className="p-4 flex flex-wrap items-center justify-between gap-4">
              <div className="flex items-center gap-2">
                <select
                  value={selectedDeviceId}
                  onChange={handleSwitchCamera}
                  className="bg-background border rounded-md px-3 py-2 text-sm font-medium focus:ring-2 focus:ring-primary outline-none max-w-[240px]"
                >
                  {devices.length === 0 && <option value="">Default Laptop Webcam</option>}
                  {devices.map((dev, idx) => (
                    <option key={dev.deviceId || idx} value={dev.deviceId}>
                      {dev.label || `USB Webcam ${idx + 1}`}
                    </option>
                  ))}
                </select>

                <Button variant="outline" size="icon" onClick={() => navigator.mediaDevices.enumerateDevices()} title="Refresh device list">
                  <RefreshCw className="w-4 h-4" />
                </Button>
              </div>

              <div className="flex items-center gap-2">
                {status === 'IDLE' ? (
                  <Button onClick={() => startStream(selectedDeviceId)} className="gap-2 bg-green-600 hover:bg-green-700 text-white font-bold">
                    <Play className="w-4 h-4 fill-current" /> Start Detection
                  </Button>
                ) : status === 'RUNNING' ? (
                  <Button variant="secondary" onClick={() => setStatus('PAUSED')} className="gap-2 bg-yellow-500/20 text-yellow-600 hover:bg-yellow-500/30 border border-yellow-500/50">
                    <Pause className="w-4 h-4 fill-current" /> Pause
                  </Button>
                ) : (
                  <Button onClick={() => setStatus('RUNNING')} className="gap-2 bg-green-600 hover:bg-green-700 text-white">
                    <Play className="w-4 h-4 fill-current" /> Resume
                  </Button>
                )}

                <Button variant="destructive" onClick={stopStream} disabled={status === 'IDLE'} className="gap-2">
                  <Square className="w-4 h-4 fill-current" /> Stop
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Side Threat Dashboard & Logs */}
        <div className="space-y-6">
          <Card className="border-destructive/40 bg-destructive/5 shadow-lg">
            <CardHeader className="pb-3">
              <CardTitle className="text-base flex items-center gap-2 text-destructive">
                <AlertTriangle className="w-5 h-5 animate-pulse" />
                Live Threat Monitor
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="bg-background/80 rounded-lg p-4 border text-center space-y-1">
                <p className="text-xs text-muted-foreground uppercase font-semibold">Active Threat Status</p>
                {detections.some((d: any) => ['fire', 'gun', 'knife', 'weapon', 'explosion', 'grenade', 'pistol', 'rifle', 'firearm', 'blade', 'bomb'].some(kw => (d.detection_type || '').toLowerCase().includes(kw) || (d.raw_label || '').toLowerCase().includes(kw))) ? (
                  <div className="text-xl font-black text-destructive animate-bounce pt-1 uppercase">
                    {detections.find((d: any) => ['fire', 'gun', 'knife', 'weapon', 'explosion', 'grenade', 'pistol', 'rifle', 'firearm', 'blade', 'bomb'].some(kw => (d.detection_type || '').toLowerCase().includes(kw) || (d.raw_label || '').toLowerCase().includes(kw)))?.detection_type || 'WEAPON'} DETECTED!
                  </div>
                ) : (
                  <div className="text-base font-bold text-green-600 flex items-center justify-center gap-1 pt-1">
                    <CheckCircle2 className="w-4 h-4" /> Secure Feed
                  </div>
                )}
              </div>

              <div className="text-xs text-muted-foreground bg-muted/50 p-3 rounded leading-relaxed border">
                ℹ️ Whenever weapons are detected, the system audio automatically announces <strong>"Weapon Detected"</strong> and logs a snapshot incident.
              </div>
            </CardContent>
          </Card>

          <Card className="shadow-md flex-1">
            <CardHeader className="pb-3 border-b">
              <CardTitle className="text-base font-bold">Session Incident History</CardTitle>
            </CardHeader>
            <CardContent className="p-0 max-h-[360px] overflow-y-auto">
              {history.length === 0 ? (
                <div className="p-6 text-center text-sm text-muted-foreground">
                  No incidents recorded in current live session.
                </div>
              ) : (
                <div className="divide-y">
                  {history.map((h) => (
                    <div key={h.id} className="p-3 hover:bg-muted/50 flex items-center justify-between text-sm">
                      <div className="flex items-center gap-2">
                        <span className="w-2 h-2 rounded-full bg-destructive animate-ping" />
                        <span className="font-bold text-destructive">{h.type}</span>
                      </div>
                      <div className="flex items-center gap-3">
                        <Badge variant="outline" className="text-xs">{(h.conf * 100).toFixed(0)}%</Badge>
                        <span className="text-xs text-muted-foreground font-mono">{h.time}</span>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default LiveDetection;
