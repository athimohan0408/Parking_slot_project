import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import AdminDashboard from './pages/AdminDashboard';
import DriverPortal from './pages/DriverPortal';

function App() {
  return (
    <Router>
      <div className="min-h-screen">
        <Routes>
          <Route path="/" element={<AdminDashboard />} />
          <Route path="/driver" element={<DriverPortal />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
