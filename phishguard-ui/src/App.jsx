import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import AppShell from './components/layout/AppShell';
import Home from './pages/Home';
import UrlScanner from './pages/UrlScanner';
import BulkScanner from './pages/BulkScanner';
import EmailScanner from './pages/EmailScanner';
import ModelStatus from './pages/ModelStatus';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<AppShell />}>
          <Route index element={<Home />} />
          <Route path="url-scanner" element={<UrlScanner />} />
          <Route path="bulk-scanner" element={<BulkScanner />} />
          <Route path="email-scanner" element={<EmailScanner />} />
          <Route path="model-status" element={<ModelStatus />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
