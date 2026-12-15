import React, { useState, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { UploadCloud, FileVideo, Image as ImageIcon, ShieldAlert, CheckCircle2, Film, Activity } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import axios from 'axios';
import { reportsApi } from '@/services/api';

const UploadAnalyze: React.FC = () => {
  const [isDragging, setIsDragging] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [incident, setIncident] = useState<any>(null);
  const [error, setError] = useState('');

  const onDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const onDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const onDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      setFile(e.dataTransfer.files[0]);
    }
  }, []);

  const handleProcess = async () => {
    if (!file) return;
    setIsProcessing(true);
    setError('');
    setIncident(null);
    try {
      const formData = new FormData();
      formData.append('file', file);
      const token = localStorage.getItem('token');
      const isVideo = file.type.includes('video') || file.name.match(/\.(mp4|avi|mov|mkv|webm)$/i);
      const endpoint = isVideo ? '/api/detect/video' : '/api/detect/image';

      const res = await axios.post(`http://localhost:8000${endpoint}`, formData, {
        headers: { Authorization: `Bearer ${token}` }
      });

      const data = res.data;
      const dets = data.bounding_boxes || data.detections || [];
      
      setIncident({
        id: data.incident_id,
        status: 'Completed',
        isVideo: isVideo,
        media_url: data.processed_video || data.annotated_image || data.original_video,
        proc_time: data.processing_time,
        total_dets: data.total_detections || dets.length,
        report_url: data.report_url,
        timeline: data.detection_timeline || [],
        detections: dets
      });

      // Voice alarm for detected threats
      const hasFire = dets.some((d: any) => d.detection_type?.toLowerCase().includes('fire') || d.detection_type?.toLowerCase().includes('smoke'));
      const hasWeapon = dets.some((d: any) => !d.detection_type?.toLowerCase().includes('fire') && !d.detection_type?.toLowerCase().includes('smoke') && (d.severity === 'Critical' || d.detection_type?.toLowerCase().includes('weapon') || d.detection_type?.toLowerCase().includes('gun') || d.detection_type?.toLowerCase().includes('knife') || d.detection_type?.toLowerCase().includes('grenade') || d.detection_type?.toLowerCase().includes('explosion')));
      
      if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
        if (hasFire && hasWeapon) {
          const utterance = new SpeechSynthesisUtterance("Critical Alert: Fire and Weapon Detected");
          utterance.rate = 1.1;
          window.speechSynthesis.speak(utterance);
        } else if (hasFire) {
          const utterance = new SpeechSynthesisUtterance("Fire Detected");
          utterance.rate = 1.1;
          window.speechSynthesis.speak(utterance);
        } else if (hasWeapon) {
          const utterance = new SpeechSynthesisUtterance("Weapon Detected");
          utterance.rate = 1.1;
          window.speechSynthesis.speak(utterance);
        }
      }
      setIsProcessing(false);
    } catch (err: any) {
      setError(err.response?.data?.detail || "AI Analysis failed. Please check backend model logs.");
      setIsProcessing(false);
    }
  };

  const handleDownloadReport = async (incidentId: number) => {
    try {
      await reportsApi.download(incidentId);
    } catch {
      alert("Failed to download PDF report");
    }
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-500 max-w-5xl mx-auto p-4">
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight flex items-center gap-3">
          <UploadCloud className="w-8 h-8 text-primary" /> Upload & Analyze Media
        </h1>
        <p className="text-muted-foreground mt-1">Real-time YOLOv8 automated threat parsing for videos and static imagery.</p>
      </div>

      <Card className="shadow-lg">
        <CardContent className="pt-6">
          <div
            onDragOver={onDragOver}
            onDragLeave={onDragLeave}
            onDrop={onDrop}
            className={`border-2 border-dashed rounded-xl p-12 text-center transition-all ${
              isDragging ? 'border-primary bg-primary/5' : 'border-border hover:border-primary/50 hover:bg-accent/30'
            }`}
          >
            <div className="flex flex-col items-center gap-4">
              <div className="w-16 h-16 rounded-full bg-primary/10 flex items-center justify-center">
                <UploadCloud className="w-8 h-8 text-primary animate-bounce" />
              </div>
              <div>
                <h3 className="text-lg font-bold">Drag & drop media footage here</h3>
                <p className="text-sm text-muted-foreground mt-1">Supports JPG, PNG, MP4, AVI, MOV, MKV (Real-time inference)</p>
              </div>
              <Button variant="outline" className="mt-2" onClick={() => document.getElementById('file-upload')?.click()}>
                Browse Local Files
              </Button>
              <input
                id="file-upload"
                type="file"
                className="hidden"
                accept=".jpg,.jpeg,.png,.mp4,.avi,.mov,.mkv,.webm"
                onChange={(e) => {
                  if (e.target.files && e.target.files.length > 0) {
                    setFile(e.target.files[0]);
                  }
                }}
              />
            </div>
          </div>

          {error && <div className="mt-4 p-3 rounded bg-destructive/10 text-destructive font-bold text-center border border-destructive/20">{error}</div>}

          {file && (
            <div className="mt-6 flex flex-col sm:flex-row items-center justify-between p-4 border rounded-xl bg-card shadow-sm gap-4">
              <div className="flex items-center gap-4">
                {file.type.includes('video') || file.name.match(/\.(mp4|avi|mov|mkv)$/i) ? (
                  <FileVideo className="w-10 h-10 text-orange-500 animate-pulse" />
                ) : (
                  <ImageIcon className="w-10 h-10 text-blue-500" />
                )}
                <div>
                  <p className="font-bold text-base">{file.name}</p>
                  <p className="text-xs text-muted-foreground">{(file.size / 1024 / 1024).toFixed(2)} MB • Ready for inference</p>
                </div>
              </div>
              <Button size="lg" onClick={handleProcess} disabled={isProcessing} className="w-full sm:w-auto bg-primary font-bold shadow">
                {isProcessing ? (
                  <span className="flex items-center gap-2"><span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"/> Running YOLOv8 Engine...</span>
                ) : 'Run AI Analysis'}
              </Button>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Analysis Results Display */}
      {incident && incident.status === 'Completed' && (
        <div className="space-y-6 animate-in zoom-in-95 duration-300">
          <Card className="border-destructive/40 shadow-xl overflow-hidden">
            <CardHeader className="bg-muted/40 border-b pb-4 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <CardTitle className="flex items-center gap-2 text-lg">
                <ShieldAlert className="w-6 h-6 text-destructive animate-pulse" />
                Inference Output Report (Incident #{incident.id})
              </CardTitle>
              <div className="flex items-center gap-2">
                <Badge variant="outline">Proc Time: {incident.proc_time}s</Badge>
                <Badge variant="destructive">Threats Found: {incident.detections?.length || 0}</Badge>
              </div>
            </CardHeader>

            <CardContent className="p-6 space-y-8">
              {/* Processed Media Display */}
              {incident.media_url && (
                <div className="rounded-xl overflow-hidden border bg-black shadow-inner flex items-center justify-center max-h-[500px]">
                  {incident.isVideo ? (
                    <video
                      src={`http://localhost:8000${incident.media_url}`}
                      controls
                      autoPlay
                      className="w-full h-full object-contain"
                    />
                  ) : (
                    <img
                      src={`http://localhost:8000${incident.media_url}`}
                      alt="AI Annotated Output"
                      className="w-full h-full object-contain"
                    />
                  )}
                </div>
              )}

              {/* Detections Cards Grid */}
              <div className="space-y-3">
                <h3 className="font-bold text-sm uppercase tracking-wider text-muted-foreground flex items-center gap-2">
                  <Activity className="w-4 h-4 text-primary" /> Inferred Weapon & Hazard Objects
                </h3>
                {(!incident.detections || incident.detections.length === 0) ? (
                  <div className="p-8 text-center rounded-lg bg-green-500/10 text-green-700 font-bold border border-green-500/20 flex items-center justify-center gap-2">
                    <CheckCircle2 className="w-5 h-5" /> No weapons or hazardous anomalies detected in this media.
                  </div>
                ) : (
                  <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {incident.detections.map((det: any, idx: number) => (
                      <div key={idx} className="p-4 border-2 border-destructive/30 rounded-xl bg-destructive/5 space-y-2">
                        <div className="flex items-center justify-between">
                          <span className="text-xs font-semibold text-muted-foreground uppercase">Threat Detected</span>
                          <Badge variant="destructive" className="text-xs">{det.severity}</Badge>
                        </div>
                        <p className="text-xl font-black text-destructive">{det.detection_type}</p>
                        <div className="flex justify-between items-center text-xs pt-2 border-t">
                          <span className="text-muted-foreground">AI Confidence:</span>
                          <span className="font-mono font-bold">{(det.confidence * 100).toFixed(1)}%</span>
                        </div>
                        {det.frame_number && (
                          <div className="flex justify-between items-center text-xs">
                            <span className="text-muted-foreground">Video Frame:</span>
                            <span className="font-mono">#{det.frame_number} ({det.timestamp_sec}s)</span>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Video Timeline Breakdown */}
              {incident.isVideo && incident.timeline && incident.timeline.length > 0 && (
                <div className="space-y-3 pt-4 border-t">
                  <h3 className="font-bold text-sm uppercase tracking-wider text-muted-foreground flex items-center gap-2">
                    <Film className="w-4 h-4 text-orange-500" /> Frame Detection Timeline
                  </h3>
                  <div className="max-h-[200px] overflow-y-auto divide-y border rounded-lg bg-background">
                    {incident.timeline.map((t: any, i: number) => (
                      <div key={i} className="p-2.5 px-4 flex items-center justify-between text-xs hover:bg-muted/50">
                        <span className="font-mono font-bold text-primary">Frame #{t.frame} ({t.time}s)</span>
                        <div className="flex items-center gap-2">
                          {t.types.map((tp: string, k: number) => (
                            <Badge key={k} variant="outline" className="text-[10px] border-destructive text-destructive">{tp}</Badge>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Download PDF Report Button */}
              <div className="pt-4 border-t flex justify-end">
                <Button size="lg" onClick={() => handleDownloadReport(incident.id)} variant="outline" className="gap-2 font-bold border-primary text-primary hover:bg-primary/10">
                  📄 Download Verified PDF Incident Report
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
};

export default UploadAnalyze;
