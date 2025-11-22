import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import MarketOrders from './pages/MarketOrders';
import LimitOrders from './pages/LimitOrders';
import StopLimit from './pages/StopLimit';
import OCO from './pages/OCO';
import TWAP from './pages/TWAP';
import GridStrategy from './pages/GridStrategy';
import Logs from './pages/Logs';
import Settings from './pages/Settings';

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/market" element={<MarketOrders />} />
          <Route path="/limit" element={<LimitOrders />} />
          <Route path="/stop-limit" element={<StopLimit />} />
          <Route path="/oco" element={<OCO />} />
          <Route path="/twap" element={<TWAP />} />
          <Route path="/grid" element={<GridStrategy />} />
          <Route path="/logs" element={<Logs />} />
          <Route path="/settings" element={<Settings />} />
        </Routes>
      </Layout>
    </Router>
  );
}

export default App;
