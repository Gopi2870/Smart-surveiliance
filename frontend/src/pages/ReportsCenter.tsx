import { useState, useEffect } from 'react';
import { Card, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Download } from 'lucide-react';
import { reportsApi } from '@/services/api';

const ReportsCenter = () => {
  const [reports, setReports] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchReports = async () => {
      try {
        const data = await reportsApi.getAll();
        setReports(data);
      } catch (error) {
        console.error("Failed to fetch reports", error);
      } finally {
        setLoading(false);
      }
    };
    fetchReports();
  }, []);

  return (
    <div className="space-y-8 animate-in fade-in duration-500 max-w-5xl mx-auto">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Reports Center</h2>
        <p className="text-muted-foreground mt-1">Access and download all generated PDF incident reports.</p>
      </div>

      <Card>
        <CardContent className="p-0">
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs text-muted-foreground uppercase bg-muted/50 border-b">
                <tr>
                  <th className="px-6 py-4 font-medium">Report ID</th>
                  <th className="px-6 py-4 font-medium">Incident ID</th>
                  <th className="px-6 py-4 font-medium">Generated At</th>
                  <th className="px-6 py-4 font-medium text-right">Download</th>
                </tr>
              </thead>
              <tbody>
                {loading ? (
                  <tr><td colSpan={4} className="text-center py-8">Loading reports...</td></tr>
                ) : reports.length === 0 ? (
                  <tr><td colSpan={4} className="text-center py-8">No reports available.</td></tr>
                ) : (
                  reports.map((report) => (
                    <tr key={report.id} className="border-b hover:bg-muted/50 transition-colors">
                      <td className="px-6 py-4 font-medium">REP-{report.id}</td>
                      <td className="px-6 py-4">INC-{report.incident_id}</td>
                      <td className="px-6 py-4 text-muted-foreground">{new Date(report.generated_at).toLocaleString()}</td>
                      <td className="px-6 py-4 text-right">
                        <Button variant="outline" size="sm" onClick={() => reportsApi.download(report.incident_id)} className="gap-2">
                          <Download className="w-4 h-4" /> PDF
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

export default ReportsCenter;
