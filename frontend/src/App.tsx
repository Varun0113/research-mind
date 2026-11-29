import React, { useEffect, useState } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import { checkHealth } from './services/api';
import { PapersProvider } from './store/PapersContext';
import { ThemeProvider } from './store/ThemeContext';

const App: React.FC = () => {
  const [healthStatus, setHealthStatus] = useState<string>('checking...');

  useEffect(() => {
    let isMounted = true;
    const pollHealth = () => {
      checkHealth()
        .then((data) => {
          if (isMounted) setHealthStatus(data.status);
        })
        .catch(() => {
          if (isMounted) setHealthStatus('disconnected');
        });
    };

    pollHealth();
    const interval = setInterval(pollHealth, 15000);
    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, []);

  return (
    <ThemeProvider>
      <PapersProvider>
        <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
          <Routes>
            <Route path="*" element={<Dashboard apiStatus={healthStatus} />} />
          </Routes>
        </Router>
      </PapersProvider>
    </ThemeProvider>
  );
};

export default App;
