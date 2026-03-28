import { useEffect } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuthStore } from './store/authStore';
import Layout from './components/shared/Layout';
import LoginPage from './components/shared/LoginPage';
import MeetingList from './components/meetings/MeetingList';
import MeetingDetail from './components/meetings/MeetingDetail';
import ActionTracker from './components/actions/ActionTracker';
import SearchPage from './components/search/SearchPage';
import Dashboard from './components/dashboard/Dashboard';
import RealTimeView from './components/transcripts/RealTimeView';

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export default function App() {
  const loadFromStorage = useAuthStore((s) => s.loadFromStorage);

  useEffect(() => {
    loadFromStorage();
  }, [loadFromStorage]);

  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route
        path="/*"
        element={
          <ProtectedRoute>
            <Layout>
              <Routes>
                <Route path="/" element={<Navigate to="/meetings" replace />} />
                <Route path="/meetings" element={<MeetingList />} />
                <Route path="/meetings/:id" element={<MeetingDetail />} />
                <Route path="/meetings/:id/live" element={<RealTimeView />} />
                <Route path="/actions" element={<ActionTracker />} />
                <Route path="/search" element={<SearchPage />} />
                <Route path="/dashboard" element={<Dashboard />} />
              </Routes>
            </Layout>
          </ProtectedRoute>
        }
      />
    </Routes>
  );
}
