import { useState, useEffect } from 'react';
import ChatInterface from './components/ChatInterface';
import BillUpload from './components/BillUpload';
import ExpiringItems from './components/ExpiringItems';
import InventoryManagement from './components/InventoryManagement';
import ModelAccuracyDashboard from './components/ModelAccuracyDashboard';
import ConversationHistory from './components/ConversationHistory';
import { healthCheck } from './services/api';
import { ChefHat, Upload, Clock, Sparkles, Heart, Package, Brain, MessageSquare } from 'lucide-react';
import NutritionDashboard from './components/NutritionDashboard';

function App() {
  const [activeTab, setActiveTab] = useState('chat');
  const [backendStatus, setBackendStatus] = useState('checking');

  useEffect(() => {
    checkBackendHealth();
    const interval = setInterval(checkBackendHealth, 30000); // Check every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const checkBackendHealth = async () => {
    try {
      await healthCheck();
      setBackendStatus('online');
    } catch (error) {
      setBackendStatus('offline');
    }
  };

  return (
    <div className="min-h-screen relative overflow-hidden">
      {/* Animated Background Elements */}
      <div className="fixed inset-0 -z-10 overflow-hidden pointer-events-none">
        <div className="absolute top-0 left-1/4 w-96 h-96 bg-orange-200 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-blob"></div>
        <div className="absolute top-0 right-1/4 w-96 h-96 bg-amber-200 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-blob animation-delay-2000"></div>
        <div className="absolute bottom-0 left-1/2 w-96 h-96 bg-yellow-200 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-blob animation-delay-4000"></div>
      </div>

      {/* Header */}
      <header className="glass-effect-strong sticky top-0 z-50 border-b-2 border-orange-200/50 shadow-lg">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-5">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className="relative">
                <div className="absolute inset-0 bg-gradient-to-br from-orange-500 to-amber-500 rounded-2xl blur-lg opacity-50"></div>
                <div className="relative bg-gradient-to-br from-orange-500 to-amber-500 p-3 rounded-2xl shadow-xl transform hover:scale-105 transition-transform">
                  <ChefHat className="w-8 h-8 text-white" />
                </div>
              </div>
              <div>
                <h1 className="text-3xl font-bold gradient-text flex items-center space-x-2">
                  <span>Agentic Kitchen Copilot</span>
                  <Sparkles className="w-6 h-6 text-amber-500 animate-pulse" />
                </h1>
                <p className="text-sm text-gray-600 font-medium">AI Kitchen Assistant</p>
              </div>
            </div>
            <div className="flex items-center space-x-3 bg-white/80 px-4 py-2 rounded-full border border-orange-200 shadow-sm">
              <div className={`w-3 h-3 rounded-full ${backendStatus === 'online' ? 'bg-green-500 animate-pulse' : backendStatus === 'offline' ? 'bg-red-500' : 'bg-yellow-500 animate-pulse'}`}></div>
              <span className="text-sm font-medium text-gray-700">
                {backendStatus === 'online' ? 'Online' : backendStatus === 'offline' ? 'Offline' : 'Checking...'}
              </span>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="flex space-x-2 bg-white/60 backdrop-blur-lg rounded-2xl p-2 shadow-lg border border-orange-100">
          <button
            onClick={() => setActiveTab('chat')}
            className={`flex-1 px-6 py-4 font-semibold rounded-xl transition-all duration-300 ${
              activeTab === 'chat'
                ? 'gradient-bg text-white shadow-lg transform scale-105'
                : 'text-gray-600 hover:bg-orange-50'
            }`}
          >
            <div className="flex items-center justify-center space-x-2">
              <ChefHat className="w-5 h-5" />
              <span>Chat</span>
            </div>
          </button>
          <button
            onClick={() => setActiveTab('inventory')}
            className={`flex-1 px-6 py-4 font-semibold rounded-xl transition-all duration-300 ${
              activeTab === 'inventory'
                ? 'gradient-bg text-white shadow-lg transform scale-105'
                : 'text-gray-600 hover:bg-orange-50'
            }`}
          >
            <div className="flex items-center justify-center space-x-2">
              <Package className="w-5 h-5" />
              <span>Inventory</span>
            </div>
          </button>
          <button
            onClick={() => setActiveTab('bill')}
            className={`flex-1 px-6 py-4 font-semibold rounded-xl transition-all duration-300 ${
              activeTab === 'bill'
                ? 'gradient-bg text-white shadow-lg transform scale-105'
                : 'text-gray-600 hover:bg-orange-50'
            }`}
          >
            <div className="flex items-center justify-center space-x-2">
              <Upload className="w-5 h-5" />
              <span>Upload Bill</span>
            </div>
          </button>
          <button
            onClick={() => setActiveTab('expiring')}
            className={`flex-1 px-6 py-4 font-semibold rounded-xl transition-all duration-300 ${
              activeTab === 'expiring'
                ? 'gradient-bg text-white shadow-lg transform scale-105'
                : 'text-gray-600 hover:bg-orange-50'
            }`}
          >
            <div className="flex items-center justify-center space-x-2">
              <Clock className="w-5 h-5" />
              <span>Expiring Items</span>
            </div>
          </button>
          <button
            onClick={() => setActiveTab('nutrition')}
            className={`flex-1 px-6 py-4 font-semibold rounded-xl transition-all duration-300 ${
              activeTab === 'nutrition'
                ? 'gradient-bg text-white shadow-lg transform scale-105'
                : 'text-gray-600 hover:bg-orange-50'
            }`}
          >
            <div className="flex items-center justify-center space-x-2">
              <Heart className="w-5 h-5" />
              <span>Nutrition</span>
            </div>
          </button>
          <button
            onClick={() => setActiveTab('accuracy')}
            className={`flex-1 px-6 py-4 font-semibold rounded-xl transition-all duration-300 ${
              activeTab === 'accuracy'
                ? 'gradient-bg text-white shadow-lg transform scale-105'
                : 'text-gray-600 hover:bg-orange-50'
            }`}
          >
            <div className="flex items-center justify-center space-x-2">
              <Brain className="w-5 h-5" />
              <span>Model Accuracy</span>
            </div>
          </button>
          <button
            onClick={() => setActiveTab('history')}
            className={`flex-1 px-6 py-4 font-semibold rounded-xl transition-all duration-300 ${
              activeTab === 'history'
                ? 'gradient-bg text-white shadow-lg transform scale-105'
                : 'text-gray-600 hover:bg-orange-50'
            }`}
          >
            <div className="flex items-center justify-center space-x-2">
              <MessageSquare className="w-5 h-5" />
              <span>Chat History</span>
            </div>
          </button>
        </div>
      </div>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-12">
        {activeTab === 'chat' && <ChatInterface />}
        {activeTab === 'inventory' && <InventoryManagement />}
        {activeTab === 'bill' && <BillUpload />}
        {activeTab === 'expiring' && <ExpiringItems />}
        {activeTab === 'nutrition' && <NutritionDashboard />}
        {activeTab === 'accuracy' && <ModelAccuracyDashboard />}
        {activeTab === 'history' && <ConversationHistory />}
      </main>

      {/* Footer */}
      <footer className="mt-16 py-8 border-t-2 border-orange-200/50 bg-white/50 backdrop-blur-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <p className="text-gray-600 font-medium">
            Built with ❤️ for smart cooking and healthy living
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;
