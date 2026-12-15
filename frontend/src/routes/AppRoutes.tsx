
import { Routes, Route, Navigate } from 'react-router-dom';
import LandingPage from '@/pages/LandingPage';
import Dashboard from '@/pages/Dashboard';
import UploadAnalyze from '@/pages/UploadAnalyze';
import IncidentHistory from '@/pages/IncidentHistory';
import Profile from '@/pages/Profile';
import AdminPanel from '@/pages/AdminPanel';
import NotificationCenter from '@/pages/NotificationCenter';
import ActivityLogs from '@/pages/ActivityLogs';
import ReportsCenter from '@/pages/ReportsCenter';
import Login from '@/pages/Login';
import Register from '@/pages/Register';
import LiveMonitoring from '@/pages/LiveMonitoring';
import CameraManagement from '@/pages/CameraManagement';
import LiveDetection from '@/pages/LiveDetection';
import { ProtectedRoute } from './ProtectedRoute';

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      
      {/* Protected Routes */}
      <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
      <Route path="/live-monitoring" element={<ProtectedRoute><LiveMonitoring /></ProtectedRoute>} />
      <Route path="/live-detection" element={<ProtectedRoute><LiveDetection /></ProtectedRoute>} />
      <Route path="/cameras" element={<ProtectedRoute><CameraManagement /></ProtectedRoute>} />
      <Route path="/analyze" element={<ProtectedRoute><UploadAnalyze /></ProtectedRoute>} />
      <Route path="/history" element={<ProtectedRoute><IncidentHistory /></ProtectedRoute>} />
      <Route path="/reports" element={<ProtectedRoute><ReportsCenter /></ProtectedRoute>} />
      <Route path="/notifications" element={<ProtectedRoute><NotificationCenter /></ProtectedRoute>} />
      <Route path="/profile" element={<ProtectedRoute><Profile /></ProtectedRoute>} />
      
      {/* Admin Routes */}
      <Route path="/admin" element={<ProtectedRoute requireAdmin><AdminPanel /></ProtectedRoute>} />
      <Route path="/admin/incidents" element={<ProtectedRoute requireAdmin><IncidentHistory adminView /></ProtectedRoute>} />
      <Route path="/logs" element={<ProtectedRoute requireAdmin><ActivityLogs /></ProtectedRoute>} />
      
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
