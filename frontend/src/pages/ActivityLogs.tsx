import { useState, useEffect } from 'react';
import { Card, CardContent } from '@/components/ui/card';
import { adminApi } from '@/services/api';
import { Activity } from 'lucide-react';

const ActivityLogs = () => {
  const [logs, setLogs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchLogs = async () => {
      try {
        const data = await adminApi.getLogs();
        setLogs(data);
      } catch {
        console.error("Failed to fetch logs");
      } finally {
        setLoading(false);
      }
    };
    fetchLogs();
  }, []);

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">System Activity Logs</h2>
        <p className="text-muted-foreground mt-1">Audit trail of all system actions.</p>
      </div>

      <Card>
        <CardContent className="p-0">
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs text-muted-foreground uppercase bg-muted/50 border-b">
                <tr>
                  <th className="px-6 py-4 font-medium">Log ID</th>
                  <th className="px-6 py-4 font-medium">Timestamp</th>
                  <th className="px-6 py-4 font-medium">User ID</th>
                  <th className="px-6 py-4 font-medium">Action</th>
                  <th className="px-6 py-4 font-medium">Target</th>
                </tr>
              </thead>
              <tbody>
                {loading ? (
                  <tr><td colSpan={5} className="text-center py-8">Loading logs...</td></tr>
                ) : logs.length === 0 ? (
                  <tr><td colSpan={5} className="text-center py-8">No logs found</td></tr>
                ) : (
                  logs.map((log) => (
                    <tr key={log.id} className="border-b hover:bg-muted/50 transition-colors">
                      <td className="px-6 py-4 font-medium">{log.id}</td>
                      <td className="px-6 py-4 text-muted-foreground">{new Date(log.timestamp).toLocaleString()}</td>
                      <td className="px-6 py-4">{log.user_id}</td>
                      <td className="px-6 py-4 flex items-center gap-2">
                        <Activity className="w-4 h-4 text-primary" /> {log.action}
                      </td>
                      <td className="px-6 py-4 text-muted-foreground">
                        {log.target_type ? `${log.target_type} #${log.target_id}` : 'System'}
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

export default ActivityLogs;
