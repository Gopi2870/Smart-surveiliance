import { useState, useEffect } from 'react';
import { Camera, AlertTriangle, Maximize2, ShieldAlert } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { api } from '@/services/api';

interface CameraType {
  id: number;
  camera_name: string;
  status: string;
}

export default function LiveMonitoring() {
  const [cameras, setCameras] = useState<CameraType[]>([]);
  const [alerts, setAlerts] = useState<any[]>([]);

  useEffect(() => {
    // Fetch active cameras
    const fetchCameras = async () => {
      try {
        const response = await api.get('/cameras/');
        setCameras(response.data.filter((c: CameraType) => c.status === 'Online'));
      } catch (error) {
        console.error('Failed to fetch cameras', error);
      }
    };

    fetchCameras();
    // Poll for alerts every 3 seconds
    const interval = setInterval(async () => {
      try {
        const alertsResp = await api.get('/alerts/?limit=5');
        setAlerts(alertsResp.data);
      } catch (e) {
        console.error(e);
      }
    }, 3000);

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Live Monitoring</h1>
          <p className="text-muted-foreground mt-2">Real-time CCTV surveillance with AI detection.</p>
        </div>
        <div className="flex gap-4">
          <Card className="bg-destructive/10 border-destructive border-2">
            <CardContent className="p-4 flex items-center gap-4">
              <ShieldAlert className="w-8 h-8 text-destructive" />
              <div>
                <p className="text-sm font-medium text-destructive">Critical Alerts</p>
                <p className="text-2xl font-bold text-destructive">{alerts.filter(a => a.severity === 'Critical').length}</p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-4">
        {/* Main Video Grid */}
        <div className="lg:col-span-3 grid gap-4 grid-cols-1 md:grid-cols-2">
          {cameras.length === 0 ? (
            <div className="col-span-full h-[60vh] flex flex-col items-center justify-center border-2 border-dashed rounded-lg bg-card text-muted-foreground">
              <Camera className="w-16 h-16 mb-4 opacity-20" />
              <h2 className="text-xl font-medium">No active streams</h2>
              <p>Go to Camera Management to start a stream.</p>
            </div>
          ) : (
            cameras.map(cam => (
              <Card key={cam.id} className="overflow-hidden relative bg-black border-2 border-primary/20">
                <div className="absolute top-2 left-2 z-10 bg-black/60 px-2 py-1 rounded text-white text-xs flex items-center gap-2 backdrop-blur-sm">
                  <div className="w-2 h-2 rounded-full bg-red-500 animate-pulse" />
                  {cam.camera_name}
                </div>
                <div className="absolute top-2 right-2 z-10">
                  <Button variant="ghost" size="icon" className="h-8 w-8 text-white hover:bg-black/40">
                    <Maximize2 className="w-4 h-4" />
                  </Button>
                </div>
                <img 
                  src={`http://localhost:8000/stream/feed/${cam.id}`} 
                  alt={cam.camera_name}
                  className="w-full h-full object-cover aspect-video"
                  onError={(e) => {
                    e.currentTarget.style.display = 'none';
                    e.currentTarget.parentElement!.classList.add('flex', 'items-center', 'justify-center');
                    e.currentTarget.parentElement!.innerHTML += '<div class="text-white">Feed unavailable</div>';
                  }}
                />
              </Card>
            ))
          )}
        </div>

        {/* Live Alerts Sidebar */}
        <Card className="h-[calc(100vh-12rem)] flex flex-col">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-orange-500" />
              Live Alerts
            </CardTitle>
          </CardHeader>
          <CardContent className="flex-1 overflow-y-auto space-y-4">
            {alerts.length === 0 ? (
              <p className="text-sm text-muted-foreground text-center mt-10">No recent alerts.</p>
            ) : (
              alerts.map(alert => (
                <div key={alert.id} className={`p-3 rounded-lg border-l-4 ${alert.severity === 'Critical' ? 'border-red-500 bg-red-500/10' : 'border-orange-500 bg-orange-500/10'}`}>
                  <div className="flex justify-between items-start">
                    <p className="font-semibold text-sm">{alert.alert_type}</p>
                    <span className="text-xs text-muted-foreground">{new Date(alert.timestamp).toLocaleTimeString()}</span>
                  </div>
                  <p className="text-xs mt-1 text-muted-foreground">{alert.message}</p>
                </div>
              ))
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
