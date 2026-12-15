import React, { useEffect, useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Activity, Flame, ShieldAlert, FileWarning, Video, Camera, Image, Film, BarChart3, PieChart as PieIcon } from 'lucide-react';
import { LineChart, Line, BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { dashboardApi } from '@/services/api';

const COLORS = ['#ef4444', '#f97316', '#eab308', '#3b82f6', '#10b981'];

const Dashboard: React.FC = () => {
  const [stats, setStats] = useState<any>(null);
  const [lastUpdated, setLastUpdated] = useState<string>('');

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const data = await dashboardApi.getStats();
        setStats(data);
        setLastUpdated(new Date().toLocaleTimeString());
      } catch {
        // Ignore background polling error
      }
    };
    fetchStats();
    const interval = setInterval(fetchStats, 3000); // Live real-time update without refresh
    return () => clearInterval(interval);
  }, []);

  if (!stats) return <div className="p-8 text-center text-muted-foreground animate-pulse">Loading dynamic AI analytics dashboard...</div>;

  const charts = stats.charts || {
    detectionTrends: [],
    confidenceDistribution: [],
    detectionSources: [],
    dailyIncidents: []
  };

  const activity = stats.recentActivity || {
    latestDetections: [],
    recentAlerts: [],
    recentReports: [],
    recentIncidents: []
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-500 max-w-7xl mx-auto">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b pb-4">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight">AI Analytics Dashboard</h1>
          <p className="text-muted-foreground mt-1">Real-time surveillance intelligence and automated threat distribution.</p>
        </div>
        <div className="flex items-center gap-2 text-xs text-muted-foreground bg-card px-3 py-1.5 rounded-full border shadow-sm">
          <span className="w-2 h-2 rounded-full bg-green-500 animate-ping" />
          Live Auto-Sync: {lastUpdated}
        </div>
      </div>

      {/* Dashboard Metrics Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card className="border-l-4 border-l-primary shadow">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-semibold">Total Detections</CardTitle>
            <Activity className="h-4 w-4 text-primary" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.totalDetections || stats.totalIncidents || 0}</div>
            <p className="text-xs text-muted-foreground">All AI inferred threats</p>
          </CardContent>
        </Card>

        <Card className="border-l-4 border-l-destructive shadow bg-destructive/5">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-semibold text-destructive">Critical Incidents</CardTitle>
            <ShieldAlert className="h-4 w-4 text-destructive animate-bounce" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-destructive">{stats.criticalIncidents || 0}</div>
            <p className="text-xs text-destructive/80">Weapons & high hazards</p>
          </CardContent>
        </Card>

        <Card className="border-l-4 border-l-green-500 shadow">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-semibold">Active Cameras</CardTitle>
            <Camera className="h-4 w-4 text-green-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.activeCameras || 1}</div>
            <p className="text-xs text-muted-foreground">Online stream nodes</p>
          </CardContent>
        </Card>

        <Card className="border-l-4 border-l-orange-500 shadow">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-semibold">Webcam Feeds</CardTitle>
            <Video className="h-4 w-4 text-orange-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.webcamDetections || 0}</div>
            <p className="text-xs text-muted-foreground">Live laptop & USB streams</p>
          </CardContent>
        </Card>

        <Card className="shadow">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">CCTV Detections</CardTitle>
            <Film className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-xl font-bold">{stats.cctvDetections || 0}</div>
            <p className="text-xs text-muted-foreground">RTSP surveillance</p>
          </CardContent>
        </Card>

        <Card className="shadow">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Image Detections</CardTitle>
            <Image className="h-4 w-4 text-blue-500" />
          </CardHeader>
          <CardContent>
            <div className="text-xl font-bold">{stats.imageDetections || 0}</div>
            <p className="text-xs text-muted-foreground">Static media analyses</p>
          </CardContent>
        </Card>

        <Card className="shadow">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Fire Detections</CardTitle>
            <Flame className="h-4 w-4 text-orange-600" />
          </CardHeader>
          <CardContent>
            <div className="text-xl font-bold">{stats.fireDetections || 0}</div>
            <p className="text-xs text-muted-foreground">Environmental alarms</p>
          </CardContent>
        </Card>

        <Card className="shadow">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Smoke Detections</CardTitle>
            <FileWarning className="h-4 w-4 text-yellow-600" />
          </CardHeader>
          <CardContent>
            <div className="text-xl font-bold">{stats.smokeDetections || 0}</div>
            <p className="text-xs text-muted-foreground">Air quality events</p>
          </CardContent>
        </Card>
      </div>

      {/* Analytics Charts Grid */}
      <div className="grid gap-6 md:grid-cols-2">
        {/* Line Chart: Detection Trends */}
        <Card className="shadow-md">
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <Activity className="w-4 h-4 text-primary" /> Detection Trends (Weekly)
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-[280px]">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={charts.detectionTrends}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="hsl(var(--muted))" />
                  <XAxis dataKey="name" stroke="hsl(var(--muted-foreground))" fontSize={12} />
                  <YAxis stroke="hsl(var(--muted-foreground))" fontSize={12} />
                  <Tooltip contentStyle={{ backgroundColor: 'hsl(var(--card))', borderRadius: '8px' }} />
                  <Line type="monotone" dataKey="incidents" name="Threats" stroke="hsl(var(--primary))" strokeWidth={3} dot={{ r: 4 }} activeDot={{ r: 6 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        {/* Bar Chart: Confidence Distribution */}
        <Card className="shadow-md">
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <BarChart3 className="w-4 h-4 text-blue-500" /> AI Confidence Distribution
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-[280px]">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={charts.confidenceDistribution}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="hsl(var(--muted))" />
                  <XAxis dataKey="range" stroke="hsl(var(--muted-foreground))" fontSize={12} />
                  <YAxis stroke="hsl(var(--muted-foreground))" fontSize={12} />
                  <Tooltip contentStyle={{ backgroundColor: 'hsl(var(--card))', borderRadius: '8px' }} />
                  <Bar dataKey="count" name="Detections" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        {/* Pie Chart: Detection Sources */}
        <Card className="shadow-md">
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <PieIcon className="w-4 h-4 text-orange-500" /> Detection Sources Breakdown
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-[280px]">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={charts.detectionSources} dataKey="value" nameKey="source" cx="50%" cy="50%" outerRadius={90} label>
                    {charts.detectionSources.map((_entry: any, index: number) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        {/* Bar Chart: Daily Time Breakdown */}
        <Card className="shadow-md">
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <BarChart3 className="w-4 h-4 text-green-500" /> Daily Incidents Distribution
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-[280px]">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={charts.dailyIncidents}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="hsl(var(--muted))" />
                  <XAxis dataKey="day" stroke="hsl(var(--muted-foreground))" fontSize={12} />
                  <YAxis stroke="hsl(var(--muted-foreground))" fontSize={12} />
                  <Tooltip contentStyle={{ backgroundColor: 'hsl(var(--card))', borderRadius: '8px' }} />
                  <Bar dataKey="count" name="Events" fill="#10b981" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Recent Activity Lists Section */}
      <Card className="shadow-lg">
        <CardHeader className="border-b">
          <CardTitle className="text-lg font-bold">Live System Activity Feed</CardTitle>
        </CardHeader>
        <CardContent className="p-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {/* Latest Detections */}
            <div className="space-y-4">
              <h3 className="font-bold text-sm text-muted-foreground uppercase tracking-wider flex items-center gap-2 border-b pb-2">
                <Activity className="w-4 h-4 text-destructive" /> Latest Detections
              </h3>
              <div className="space-y-3">
                {(!activity.latestDetections || activity.latestDetections.length === 0) ? (
                  <p className="text-xs text-muted-foreground">No threats detected yet.</p>
                ) : (
                  activity.latestDetections.map((d: any, idx: number) => (
                    <div key={idx} className="flex items-center justify-between text-sm p-2 rounded bg-muted/30">
                      <span className="font-bold text-destructive">{d.detection_type}</span>
                      <Badge variant="outline" className="text-xs">{(d.confidence * 100).toFixed(0)}%</Badge>
                    </div>
                  ))
                )}
              </div>
            </div>

            {/* Recent Alerts */}
            <div className="space-y-4">
              <h3 className="font-bold text-sm text-muted-foreground uppercase tracking-wider flex items-center gap-2 border-b pb-2">
                <ShieldAlert className="w-4 h-4 text-orange-500" /> Recent Alerts
              </h3>
              <div className="space-y-3">
                {(!activity.recentAlerts || activity.recentAlerts.length === 0) ? (
                  <p className="text-xs text-muted-foreground">No alerts triggered yet.</p>
                ) : (
                  activity.recentAlerts.map((a: any, idx: number) => (
                    <div key={idx} className="text-xs space-y-0.5 p-2 rounded bg-muted/30">
                      <p className="font-bold text-foreground">{a.title}</p>
                      <p className="text-muted-foreground line-clamp-1">{a.message}</p>
                    </div>
                  ))
                )}
              </div>
            </div>

            {/* Recent Reports */}
            <div className="space-y-4">
              <h3 className="font-bold text-sm text-muted-foreground uppercase tracking-wider flex items-center gap-2 border-b pb-2">
                <Film className="w-4 h-4 text-blue-500" /> Recent Files Processed
              </h3>
              <div className="space-y-3">
                {(!activity.recentIncidents || activity.recentIncidents.length === 0) ? (
                  <p className="text-xs text-muted-foreground">No files uploaded yet.</p>
                ) : (
                  activity.recentIncidents.map((inc: any, idx: number) => (
                    <div key={idx} className="flex items-center justify-between text-xs p-2 rounded bg-muted/30">
                      <span className="font-medium truncate max-w-[150px]">{inc.file_name}</span>
                      <Badge variant={inc.status === 'Completed' ? 'default' : 'secondary'} className="text-[10px]">{inc.status}</Badge>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default Dashboard;
