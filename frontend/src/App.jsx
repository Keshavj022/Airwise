import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import HomePage from './pages/HomePage';
import DashboardPage from './pages/DashboardPage';
import CitizenReportPage from './pages/CitizenReportPage';
import CarpoolPage from './pages/CarpoolPage';
import AnalyticsPage from './pages/AnalyticsPage';
import AuthorityDashboardPage from './pages/AuthorityDashboardPage';
import AboutPage from './pages/AboutPage';

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/report" element={<CitizenReportPage />} />
          <Route path="/carpool" element={<CarpoolPage />} />
          <Route path="/analytics" element={<AnalyticsPage />} />
          <Route path="/authority" element={<AuthorityDashboardPage />} />
          <Route path="/about" element={<AboutPage />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
