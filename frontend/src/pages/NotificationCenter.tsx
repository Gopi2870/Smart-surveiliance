import { useState, useEffect } from 'react';
import { Card, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { notificationsApi } from '@/services/api';
import { Bell, CheckCircle2 } from 'lucide-react';

const NotificationCenter = () => {
  const [notifications, setNotifications] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchNotifications = async () => {
    try {
      const data = await notificationsApi.getAll();
      setNotifications(data);
    } catch {
      console.error("Failed to fetch notifications");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchNotifications();
  }, []);

  const handleMarkRead = async (id: number) => {
    try {
      await notificationsApi.markRead(id);
      fetchNotifications();
    } catch {
      console.error("Failed to mark as read");
    }
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-500 max-w-4xl mx-auto">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold tracking-tight">Notification Center</h2>
          <p className="text-muted-foreground mt-1">View your latest alerts and system messages.</p>
        </div>
      </div>

      <Card>
        <CardContent className="p-0">
          {loading ? (
            <div className="p-8 text-center text-muted-foreground">Loading notifications...</div>
          ) : notifications.length === 0 ? (
             <div className="p-8 text-center text-muted-foreground">You have no notifications.</div>
          ) : (
            <div className="divide-y">
              {notifications.map((notif) => (
                <div key={notif.id} className={`p-6 flex items-start gap-4 transition-colors ${!notif.is_read ? 'bg-primary/5' : 'hover:bg-muted/50'}`}>
                  <div className={`mt-1 p-2 rounded-full ${!notif.is_read ? 'bg-primary/20' : 'bg-muted'}`}>
                    <Bell className={`w-5 h-5 ${!notif.is_read ? 'text-primary' : 'text-muted-foreground'}`} />
                  </div>
                  <div className="flex-1 space-y-1">
                    <h4 className={`text-sm font-semibold ${!notif.is_read ? 'text-foreground' : 'text-muted-foreground'}`}>{notif.title}</h4>
                    <p className="text-sm text-muted-foreground">{notif.message}</p>
                    <p className="text-xs text-muted-foreground pt-2">{new Date(notif.timestamp).toLocaleString()}</p>
                  </div>
                  {!notif.is_read && (
                    <Button variant="ghost" size="sm" onClick={() => handleMarkRead(notif.id)} className="text-primary hover:text-primary hover:bg-primary/10">
                      <CheckCircle2 className="w-4 h-4 mr-2" /> Mark as read
                    </Button>
                  )}
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default NotificationCenter;
