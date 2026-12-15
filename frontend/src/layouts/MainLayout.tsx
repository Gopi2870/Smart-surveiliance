import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Shield, LayoutDashboard, UploadCloud, History, Settings, LogOut, Bell, Users, FileText, ActivitySquare, Video, Camera, ShieldAlert } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { useAuth } from '@/context/AuthContext';

export const Sidebar = () => {
  const { user, logout } = useAuth();
  const location = useLocation();

  const navItem = (path: string, icon: any, label: string) => {
    const isActive = location.pathname.startsWith(path);
    return (
      <Link to={path}>
        <Button variant={isActive ? "secondary" : "ghost"} className={`w-full justify-start gap-3 ${isActive ? 'bg-secondary text-secondary-foreground font-bold' : ''}`}>
          {icon}
          {label}
        </Button>
      </Link>
    );
  };

  return (
    <div className="w-64 border-r bg-card h-screen flex flex-col">
      <div className="p-6 flex items-center gap-2 border-b">
        <Shield className="w-8 h-8 text-primary" />
        <span className="font-bold text-lg tracking-tight">SmartSurv AI</span>
      </div>
      <div className="p-4 border-b">
        <p className="text-sm font-medium">{user?.full_name}</p>
        <p className="text-xs text-muted-foreground">{user?.role?.name}</p>
      </div>
      <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
        <p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-2 ml-2">Main</p>
        {navItem("/dashboard", <LayoutDashboard className="w-5 h-5" />, "Dashboard")}
        {navItem("/live-detection", <ShieldAlert className="w-5 h-5 text-destructive" />, "Live Weapon Detection")}
        {navItem("/live-monitoring", <Video className="w-5 h-5" />, "Live Monitoring")}
        {navItem("/cameras", <Camera className="w-5 h-5" />, "Camera Management")}
        {navItem("/analyze", <UploadCloud className="w-5 h-5" />, "Upload & Analyze")}
        {navItem("/history", <History className="w-5 h-5" />, "Incident History")}
        {navItem("/reports", <FileText className="w-5 h-5" />, "Reports Center")}
        
        <p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mt-6 mb-2 ml-2">Account</p>
        {navItem("/notifications", <Bell className="w-5 h-5" />, "Notifications")}
        {navItem("/profile", <Settings className="w-5 h-5" />, "Settings")}

        {user?.role?.name === "Admin" && (
          <>
            <p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mt-6 mb-2 ml-2">Admin</p>
            {navItem("/admin", <Users className="w-5 h-5" />, "User Management")}
            {navItem("/admin/incidents", <FileText className="w-5 h-5" />, "Global Incidents")}
            {navItem("/logs", <ActivitySquare className="w-5 h-5" />, "Activity Logs")}
          </>
        )}
      </nav>
      <div className="p-4 border-t">
        <Button variant="ghost" onClick={logout} className="w-full justify-start gap-3 text-destructive hover:text-destructive hover:bg-destructive/10">
          <LogOut className="w-5 h-5" />
          Logout
        </Button>
      </div>
    </div>
  );
};

export const MainLayout = ({ children }: { children: React.ReactNode }) => {
  return (
    <div className="flex h-screen overflow-hidden bg-background">
      <Sidebar />
      <main className="flex-1 overflow-y-auto p-8 bg-muted/20 relative">
        {children}
      </main>
    </div>
  );
};
