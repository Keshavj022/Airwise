const AboutPage = () => {
  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">About AIRWISE</h1>
      <div className="prose max-w-none">
        <p className="text-gray-600 mb-4">
          AIRWISE is a comprehensive environmental intelligence platform that combines real-time pollution monitoring, 
          AI-powered analysis, citizen reporting, and carpooling coordination.
        </p>
        <h2 className="text-2xl font-bold mt-6 mb-3">Key Features</h2>
        <ul className="list-disc pl-6 text-gray-600">
          <li>Real-time pollution monitoring from multiple sources</li>
          <li>Satellite data integration (Google Earth Engine)</li>
          <li>AI-powered incident classification</li>
          <li>Smart carpooling with route matching</li>
          <li>Environmental impact tracking</li>
        </ul>
      </div>
    </div>
  );
};

export default AboutPage;
