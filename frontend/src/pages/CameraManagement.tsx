import { useState, useEffect } from 'react';
import { Camera, Plus, Edit, Trash2, Play, Square } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { api } from '@/services/api';

interface CameraType {
  id: number;
  camera_name: string;
  camera_location: string;
  camera_type: string;
  rtsp_url: string;
  status: string;
  last_active: string;
}

export default function CameraManagement() {
  const [cameras, setCameras] = useState<CameraType[]>([]);
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [editingCamera, setEditingCamera] = useState<CameraType | null>(null);
  const [formData, setFormData] = useState({
    camera_name: '',
    camera_location: '',
    camera_type: 'RTSP',
    rtsp_url: ''
  });

  const fetchCameras = async () => {
    try {
      const response = await api.get('/cameras/');
      setCameras(response.data);
    } catch (error) {
      console.error('Failed to fetch cameras', error);
    }
  };

  useEffect(() => {
    fetchCameras();
  }, []);

  const handleSave = async () => {
    try {
      if (editingCamera) {
        await api.put(`/cameras/${editingCamera.id}`, formData);
      } else {
        await api.post('/cameras/', formData);
      }
      setIsDialogOpen(false);
      setEditingCamera(null);
      setFormData({ camera_name: '', camera_location: '', camera_type: 'RTSP', rtsp_url: '' });
      fetchCameras();
    } catch (error) {
      console.error('Failed to save camera', error);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await api.delete(`/cameras/${id}`);
      fetchCameras();
    } catch (error) {
      console.error('Failed to delete camera', error);
    }
  };

  const toggleStream = async (camera: CameraType) => {
    try {
      if (camera.status === 'Online') {
        await api.post(`/stream/stop/${camera.id}`);
      } else {
        await api.post(`/stream/start/${camera.id}`);
      }
      fetchCameras();
    } catch (error: any) {
      console.error('Failed to toggle stream', error);
      alert(error.response?.data?.detail || 'Failed to toggle stream. Please check camera settings.');
    }
  };

  const handleTestConnection = async (id: number) => {
    try {
      const res = await api.post(`/cameras/${id}/test`);
      alert(res.data?.message || (res.data?.success ? "Connection Successful!" : "Connection Failed."));
    } catch {
      alert("Failed to test camera feed.");
    }
  };

  const openEdit = (camera: CameraType) => {
    setEditingCamera(camera);
    setFormData({
      camera_name: camera.camera_name,
      camera_location: camera.camera_location,
      camera_type: camera.camera_type,
      rtsp_url: camera.rtsp_url || ''
    });
    setIsDialogOpen(true);
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Camera Management</h1>
          <p className="text-muted-foreground mt-2">Manage your CCTV and IP cameras.</p>
        </div>
        <Dialog open={isDialogOpen} onOpenChange={(open: boolean) => { setIsDialogOpen(open); if (!open) setEditingCamera(null); }}>
          <DialogTrigger asChild>
            <Button className="gap-2" onClick={() => setFormData({ camera_name: '', camera_location: '', camera_type: 'RTSP', rtsp_url: '' })}>
              <Plus className="w-4 h-4" /> Add Camera
            </Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>{editingCamera ? 'Edit Camera' : 'Add New Camera'}</DialogTitle>
            </DialogHeader>
            <div className="space-y-4 py-4">
              <div className="space-y-2">
                <Label>Camera Name</Label>
                <Input value={formData.camera_name} onChange={e => setFormData({...formData, camera_name: e.target.value})} placeholder="Main Entrance" />
              </div>
              <div className="space-y-2">
                <Label>Location</Label>
                <Input value={formData.camera_location} onChange={e => setFormData({...formData, camera_location: e.target.value})} placeholder="Lobby" />
              </div>
              <div className="space-y-2">
                <Label>Camera Type</Label>
                <select className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background"
                  value={formData.camera_type} onChange={e => setFormData({...formData, camera_type: e.target.value})}>
                  <option value="RTSP">RTSP</option>
                  <option value="Webcam">Webcam</option>
                  <option value="IP">IP Camera</option>
                </select>
              </div>
              <div className="space-y-2">
                <Label>RTSP URL / Source</Label>
                <Input value={formData.rtsp_url} onChange={e => setFormData({...formData, rtsp_url: e.target.value})} placeholder="rtsp://... or 0 for webcam" />
              </div>
              <Button className="w-full" onClick={handleSave}>Save Camera</Button>
            </div>
          </DialogContent>
        </Dialog>
      </div>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {cameras.map(camera => (
          <Card key={camera.id}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-lg font-medium">
                {camera.camera_name}
              </CardTitle>
              <Camera className="w-5 h-5 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-sm space-y-2 mt-2">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Location:</span>
                  <span>{camera.camera_location}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Type:</span>
                  <span>{camera.camera_type}</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-muted-foreground">Status:</span>
                  <div className="flex items-center gap-2">
                    <span className={`w-2 h-2 rounded-full ${camera.status === 'Online' ? 'bg-green-500' : 'bg-red-500'}`} />
                    <span>{camera.status}</span>
                  </div>
                </div>
              </div>
              
              <div className="mt-6 flex flex-wrap justify-between gap-2">
                <Button variant="outline" size="sm" className="flex-1 gap-1" onClick={() => toggleStream(camera)}>
                  {camera.status === 'Online' ? <><Square className="w-4 h-4 text-red-500"/> Stop</> : <><Play className="w-4 h-4 text-green-500"/> Enable</>}
                </Button>
                <Button variant="secondary" size="sm" onClick={() => handleTestConnection(camera.id)} title="Test Connection">
                  Test
                </Button>
                <Button variant="outline" size="sm" onClick={() => openEdit(camera)}>
                  <Edit className="w-4 h-4" />
                </Button>
                <Button variant="outline" size="sm" className="text-red-500 hover:text-red-600" onClick={() => handleDelete(camera.id)}>
                  <Trash2 className="w-4 h-4" />
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
        {cameras.length === 0 && (
          <div className="col-span-full flex flex-col items-center justify-center p-12 text-muted-foreground border-2 border-dashed rounded-lg">
            <Camera className="w-12 h-12 mb-4 opacity-20" />
            <p>No cameras configured.</p>
            <p className="text-sm">Click "Add Camera" to get started.</p>
          </div>
        )}
      </div>
    </div>
  );
}
