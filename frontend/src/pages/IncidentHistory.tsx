import { useState, useEffect, useCallback } from 'react';
import { Card, CardContent } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Search, Download, Trash2, Filter } from 'lucide-react';
import { incidentsApi, reportsApi, adminApi } from '@/services/api';

const IncidentHistory = ({ adminView = false }: { adminView?: boolean }) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [incidents, setIncidents] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchIncidents = useCallback(async () => {
    try {
      const data = adminView ? await adminApi.getIncidents() : await incidentsApi.getAll();
      setIncidents(data);
    } catch {
      console.error("Failed to fetch incidents");
    } finally {
      setLoading(false);
    }
  }, [adminView]);

  useEffect(() => {
    fetchIncidents();
  }, [fetchIncidents]);

  const handleDelete = async (id: number) => {
    if (confirm("Are you sure you want to delete this incident?")) {
      try {
        if (adminView) {
            await adminApi.getIncidents(); // Mocking admin delete if we had it, but incidentsApi.delete handles auth check
            await incidentsApi.delete(id);
        } else {
            await incidentsApi.delete(id);
        }
        fetchIncidents();
      } catch {
        alert("Failed to delete");
      }
    }
  };

  const filteredIncidents = incidents.filter(inc => 
    inc.file_name.toLowerCase().includes(searchTerm.toLowerCase()) || 
    inc.id.toString().includes(searchTerm)
  );

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-3xl font-bold tracking-tight">{adminView ? "Global Incidents" : "My Incident History"}</h2>
          <p className="text-muted-foreground mt-1">Review and manage past detections and analysis reports.</p>
        </div>
      </div>

      <Card>
        <CardContent className="p-0">
          <div className="p-4 border-b flex flex-col sm:flex-row gap-4">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <Input 
                placeholder="Search by ID or file name..." 
                className="pl-9"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </div>
            <Button variant="outline" className="gap-2">
              <Filter className="w-4 h-4" /> Filters
            </Button>
          </div>
          
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs text-muted-foreground uppercase bg-muted/50 border-b">
                <tr>
                  <th className="px-6 py-4 font-medium">ID</th>
                  <th className="px-6 py-4 font-medium">File Name</th>
                  <th className="px-6 py-4 font-medium">Status</th>
                  <th className="px-6 py-4 font-medium">Findings</th>
                  <th className="px-6 py-4 font-medium">Date & Time</th>
                  <th className="px-6 py-4 font-medium text-right">Actions</th>
                </tr>
              </thead>
              <tbody>
                {loading ? (
                    <tr><td colSpan={6} className="text-center py-8">Loading...</td></tr>
                ) : filteredIncidents.length === 0 ? (
                    <tr><td colSpan={6} className="text-center py-8">No incidents found</td></tr>
                ) : (
                    filteredIncidents.map((item) => (
                    <tr key={item.id} className="border-b hover:bg-muted/50 transition-colors">
                        <td className="px-6 py-4 font-medium">#{item.id}</td>
                        <td className="px-6 py-4 text-muted-foreground">{item.file_name}</td>
                        <td className="px-6 py-4">
                            <Badge variant={item.status === 'Completed' ? 'default' : item.status === 'Failed' ? 'destructive' : 'secondary'}>
                                {item.status}
                            </Badge>
                        </td>
                        <td className="px-6 py-4">
                            {item.detections && item.detections.length > 0 ? (
                                <div className="flex gap-1 flex-wrap">
                                    {item.detections.map((d: any, i: number) => (
                                        <Badge key={i} variant="outline" className="text-xs border-destructive text-destructive">
                                            {d.detection_type}
                                        </Badge>
                                    ))}
                                </div>
                            ) : (
                                <span className="text-muted-foreground text-xs">None</span>
                            )}
                        </td>
                        <td className="px-6 py-4 text-muted-foreground">{new Date(item.created_at).toLocaleString()}</td>
                        <td className="px-6 py-4 text-right space-x-2">
                        {item.status === 'Completed' && (
                            <Button variant="ghost" size="icon" onClick={() => reportsApi.download(item.id)} className="h-8 w-8 text-primary">
                                <Download className="h-4 w-4" />
                            </Button>
                        )}
                        <Button variant="ghost" size="icon" onClick={() => handleDelete(item.id)} className="h-8 w-8 text-destructive hover:bg-destructive/10">
                            <Trash2 className="h-4 w-4" />
                        </Button>
                        </td>
                    </tr>
                    ))
                )}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default IncidentHistory;
