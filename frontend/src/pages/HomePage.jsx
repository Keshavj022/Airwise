import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Wind, MapPin, Car, BarChart3, AlertCircle, Leaf } from 'lucide-react';
import { analyticsAPI, pollutionAPI } from '../services/api';
import { getAQICategory, getAQIColor, formatNumber } from '../utils/aqiUtils';

const HomePage = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    try {
      const response = await analyticsAPI.getDashboardStats({ days: 30 });
      setStats(response.data.data);
    } catch (error) {
      console.error('Error loading stats:', error);
    } finally {
      setLoading(false);
    }
  };

  const features = [
    {
      icon: Wind,
      title: 'Real-time Monitoring',
      description: 'Track air quality from multiple sources including satellites and ground sensors',
      color: 'from-blue-500 to-cyan-500',
      link: '/dashboard'
    },
    {
      icon: AlertCircle,
      title: 'Citizen Reporting',
      description: 'Report pollution incidents with AI-powered classification and verification',
      color: 'from-orange-500 to-red-500',
      link: '/report'
    },
    {
      icon: Car,
      title: 'Smart Carpooling',
      description: 'Match with commuters on similar routes and reduce vehicular emissions',
      color: 'from-green-500 to-emerald-500',
      link: '/carpool'
    },
    {
      icon: BarChart3,
      title: 'Advanced Analytics',
      description: 'Visualize pollution trends, sources, and environmental impact metrics',
      color: 'from-purple-500 to-pink-500',
      link: '/analytics'
    },
  ];

  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <div className="bg-gradient-to-br from-blue-600 via-cyan-500 to-teal-400 text-white">
        <div className="container mx-auto px-4 py-20">
          <div className="max-w-4xl mx-auto text-center">
            <div className="mb-8 flex justify-center">
              <div className="bg-white/20 backdrop-blur-lg p-4 rounded-2xl">
                <Wind className="h-16 w-16" />
              </div>
            </div>

            <h1 className="text-5xl md:text-6xl font-bold mb-6 animate-fade-in">
              AIRWISE
            </h1>

            <p className="text-xl md:text-2xl mb-4 text-white/90">
              Public Awareness & Pollution Reduction System
            </p>

            <p className="text-lg mb-8 text-white/80 max-w-2xl mx-auto">
              Monitor air quality in real-time, report pollution incidents, and join the carpooling
              movement to create cleaner, healthier communities.
            </p>

            <div className="flex flex-wrap justify-center gap-4">
              <Link
                to="/dashboard"
                className="bg-white text-blue-600 px-8 py-3 rounded-lg font-semibold hover:bg-gray-100 transition-all duration-200 shadow-lg hover:shadow-xl transform hover:scale-105"
              >
                View Dashboard
              </Link>
              <Link
                to="/report"
                className="bg-white/10 backdrop-blur-lg border-2 border-white text-white px-8 py-3 rounded-lg font-semibold hover:bg-white/20 transition-all duration-200"
              >
                Report Incident
              </Link>
            </div>
          </div>
        </div>
      </div>

      {/* Stats Section */}
      {!loading && stats && (
        <div className="bg-white py-12 shadow-sm">
          <div className="container mx-auto px-4">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              <div className="text-center p-6 bg-gradient-to-br from-blue-50 to-cyan-50 rounded-xl">
                <div className="text-4xl font-bold text-blue-600 mb-2">
                  {formatNumber(stats.total_incidents)}
                </div>
                <div className="text-gray-600 font-medium">Incidents Reported</div>
              </div>

              <div className="text-center p-6 bg-gradient-to-br from-green-50 to-emerald-50 rounded-xl">
                <div className="text-4xl font-bold text-green-600 mb-2">
                  {formatNumber(stats.total_carpool_matches)}
                </div>
                <div className="text-gray-600 font-medium">Carpool Matches</div>
              </div>

              <div className="text-center p-6 bg-gradient-to-br from-purple-50 to-pink-50 rounded-xl">
                <div className="text-4xl font-bold text-purple-600 mb-2">
                  {stats.total_co2_saved_kg.toFixed(0)} kg
                </div>
                <div className="text-gray-600 font-medium">CO₂ Saved</div>
              </div>

              <div className="text-center p-6 bg-gradient-to-br from-orange-50 to-red-50 rounded-xl">
                <div className="text-4xl font-bold text-orange-600 mb-2">
                  {stats.avg_aqi ? Math.round(stats.avg_aqi) : 'N/A'}
                </div>
                <div className="text-gray-600 font-medium">Average AQI</div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Features Section */}
      <div className="py-20 bg-gray-50">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Comprehensive Air Quality Solution
            </h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Combining real-time data, AI-powered analysis, and community action
              to combat air pollution
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            {features.map((feature, index) => {
              const Icon = feature.icon;
              return (
                <Link
                  key={index}
                  to={feature.link}
                  className="bg-white p-6 rounded-xl shadow-md hover:shadow-xl transition-all duration-300 transform hover:-translate-y-2 card-hover"
                >
                  <div className={`bg-gradient-to-br ${feature.color} w-14 h-14 rounded-lg flex items-center justify-center mb-4`}>
                    <Icon className="h-7 w-7 text-white" />
                  </div>
                  <h3 className="text-xl font-bold text-gray-900 mb-2">
                    {feature.title}
                  </h3>
                  <p className="text-gray-600">
                    {feature.description}
                  </p>
                </Link>
              );
            })}
          </div>
        </div>
      </div>

      {/* How It Works Section */}
      <div className="py-20 bg-white">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              How AIRWISE Works
            </h2>
          </div>

          <div className="max-w-4xl mx-auto">
            <div className="space-y-12">
              {[
                {
                  step: '01',
                  title: 'Data Collection',
                  description: 'Aggregate pollution data from satellites (Google Earth Engine), AQI sensors (OpenAQ, IQAir, WAQI), and citizen reports.',
                },
                {
                  step: '02',
                  title: 'AI Analysis',
                  description: 'Machine learning models analyze pollution sources, classify incidents from images, and detect anomalies in real-time.',
                },
                {
                  step: '03',
                  title: 'Actionable Insights',
                  description: 'Generate human-readable explanations and recommendations based on pollution levels and sources.',
                },
                {
                  step: '04',
                  title: 'Community Action',
                  description: 'Enable carpooling coordination to reduce emissions and provide authorities with incident reports for action.',
                },
              ].map((item, index) => (
                <div key={index} className="flex items-start space-x-6">
                  <div className="flex-shrink-0">
                    <div className="w-16 h-16 bg-gradient-to-br from-blue-500 to-cyan-500 rounded-full flex items-center justify-center text-white font-bold text-xl">
                      {item.step}
                    </div>
                  </div>
                  <div className="flex-1">
                    <h3 className="text-2xl font-bold text-gray-900 mb-2">
                      {item.title}
                    </h3>
                    <p className="text-gray-600 text-lg">
                      {item.description}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* CTA Section */}
      <div className="bg-gradient-to-r from-blue-600 to-cyan-500 text-white py-20">
        <div className="container mx-auto px-4 text-center">
          <Leaf className="h-16 w-16 mx-auto mb-6" />
          <h2 className="text-4xl font-bold mb-4">
            Join the Movement for Clean Air
          </h2>
          <p className="text-xl mb-8 text-white/90 max-w-2xl mx-auto">
            Every action counts. Start monitoring air quality in your area,
            report pollution incidents, or share a ride to reduce emissions.
          </p>
          <div className="flex flex-wrap justify-center gap-4">
            <Link
              to="/report"
              className="bg-white text-blue-600 px-8 py-3 rounded-lg font-semibold hover:bg-gray-100 transition-all duration-200 shadow-lg"
            >
              Report an Incident
            </Link>
            <Link
              to="/carpool"
              className="bg-white/10 backdrop-blur-lg border-2 border-white text-white px-8 py-3 rounded-lg font-semibold hover:bg-white/20 transition-all duration-200"
            >
              Find a Carpool
            </Link>
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-12">
        <div className="container mx-auto px-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div>
              <div className="flex items-center space-x-2 mb-4">
                <Wind className="h-6 w-6" />
                <span className="text-xl font-bold">AIRWISE</span>
              </div>
              <p className="text-gray-400">
                Public Awareness & Pollution Reduction System with Carpooling
              </p>
            </div>

            <div>
              <h3 className="text-lg font-semibold mb-4">Quick Links</h3>
              <ul className="space-y-2 text-gray-400">
                <li><Link to="/dashboard" className="hover:text-white transition">Dashboard</Link></li>
                <li><Link to="/report" className="hover:text-white transition">Report Incident</Link></li>
                <li><Link to="/carpool" className="hover:text-white transition">Carpooling</Link></li>
                <li><Link to="/analytics" className="hover:text-white transition">Analytics</Link></li>
              </ul>
            </div>

            <div>
              <h3 className="text-lg font-semibold mb-4">Data Sources</h3>
              <ul className="space-y-2 text-gray-400">
                <li>Google Earth Engine</li>
                <li>OpenAQ API</li>
                <li>IQAir API</li>
                <li>WAQI API</li>
              </ul>
            </div>
          </div>

          <div className="border-t border-gray-800 mt-8 pt-8 text-center text-gray-400">
            <p>© 2024 AIRWISE. Built for a cleaner environment.</p>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default HomePage;
