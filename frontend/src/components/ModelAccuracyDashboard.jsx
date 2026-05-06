import { useState, useEffect } from 'react';
import { Brain, TrendingUp, Activity, Target, BarChart3, RefreshCw } from 'lucide-react';
import { getModelAccuracy } from '../services/api';

const ModelAccuracyDashboard = () => {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const fetchMetrics = async () => {
    setLoading(true);
    setError('');
    try {
      console.log('🔍 Frontend: Fetching model accuracy metrics...');
      const response = await getModelAccuracy();
      console.log('🔍 Frontend: API response:', response);
      console.log('🔍 Frontend: Response data:', response.data);
      setMetrics(response.data);
    } catch (err) {
      console.error('❌ Frontend: Error fetching metrics:', err);
      console.error('❌ Frontend: Error response:', err.response);
      setError(err.response?.data?.detail || err.message || 'Failed to load model metrics');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMetrics();
  }, []);

  const getConfidenceColor = (confidence) => {
    if (confidence >= 80) return 'text-green-600';
    if (confidence >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getSuccessRateColor = (rate) => {
    if (rate >= 90) return 'text-green-600';
    if (rate >= 70) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getModelIcon = (modelName) => {
    switch (modelName) {
      case 'recipe_generation': return <Brain className="w-6 h-6" />;
      case 'health_analysis': return <Activity className="w-6 h-6" />;
      case 'shopping_comparison': return <TrendingUp className="w-6 h-6" />;
      case 'intent_classification': return <Target className="w-6 h-6" />;
      case 'bill_parsing': return <BarChart3 className="w-6 h-6" />;
      default: return <Brain className="w-6 h-6" />;
    }
  };

  const getDisplayName = (modelName) => {
    switch (modelName) {
      case 'recipe_generation': return 'Recipe Generation';
      case 'health_analysis': return 'Health Analysis';
      case 'shopping_comparison': return 'Shopping Comparison';
      case 'intent_classification': return 'Intent Classification';
      case 'bill_parsing': return 'Bill Parsing';
      default: return modelName.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase());
    }
  };

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto p-6">
        <div className="flex items-center justify-center h-64">
          <RefreshCw className="w-8 h-8 animate-spin text-blue-500" />
          <span className="ml-3 text-gray-600">Loading model metrics...</span>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-7xl mx-auto p-6">
        <div className="bg-red-50 border-2 border-red-200 rounded-xl p-6">
          <p className="text-red-700">⚠️ {error}</p>
        </div>
      </div>
    );
  }

  if (!metrics || !metrics.models) {
    return (
      <div className="max-w-7xl mx-auto p-6">
        <div className="bg-gray-50 border-2 border-gray-200 rounded-xl p-6">
          <p className="text-gray-600">No model metrics available yet. Start using the system to see accuracy data.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto p-6">
      <div className="mb-8">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-3">
            <div className="bg-gradient-to-br from-blue-500 to-purple-500 p-3 rounded-xl shadow-lg">
              <Brain className="w-8 h-8 text-white" />
            </div>
            <div>
              <h2 className="text-4xl font-bold gradient-text">Model Accuracy Dashboard</h2>
              <p className="text-gray-600 text-lg">Track performance of all AI models in the system</p>
            </div>
          </div>
          <button
            onClick={fetchMetrics}
            className="px-4 py-2 bg-white border-2 border-blue-200 text-blue-600 rounded-xl hover:bg-blue-50 transition-all flex items-center gap-2 font-medium shadow-sm"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>
        <p className="text-sm text-gray-500">
          Last updated: {metrics.timestamp ? new Date(metrics.timestamp).toLocaleString() : 'Unknown'}
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {Object.entries(metrics.models).map(([modelName, modelData]) => {
          if (modelData.error) {
            return (
              <div key={modelName} className="bg-white rounded-xl p-6 border-2 border-gray-200 shadow-lg">
                <div className="flex items-center space-x-3 mb-4">
                  {getModelIcon(modelName)}
                  <h3 className="text-xl font-bold text-gray-800">{getDisplayName(modelName)}</h3>
                </div>
                <p className="text-gray-500 text-sm">{modelData.error}</p>
              </div>
            );
          }

          return (
            <div key={modelName} className="bg-white rounded-xl p-6 border-2 border-gray-200 shadow-lg hover:shadow-xl transition-shadow">
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-3">
                  <div className="p-2 bg-blue-50 rounded-lg">
                    {getModelIcon(modelName)}
                  </div>
                  <h3 className="text-lg font-bold text-gray-800">{getDisplayName(modelName)}</h3>
                </div>
              </div>

              <div className="space-y-4">
                {/* Success Rate */}
                <div className="flex justify-between items-center">
                  <span className="text-gray-600 text-sm">Success Rate</span>
                  <span className={`font-bold text-lg ${getSuccessRateColor(modelData.success_rate)}`}>
                    {modelData.success_rate}%
                  </span>
                </div>

                {/* Total Requests */}
                <div className="flex justify-between items-center">
                  <span className="text-gray-600 text-sm">Total Requests</span>
                  <span className="font-semibold text-gray-800">{modelData.total_requests}</span>
                </div>

                {/* Confidence Score */}
                {modelData.avg_confidence > 0 && (
                  <div className="flex justify-between items-center">
                    <span className="text-gray-600 text-sm">Avg Confidence</span>
                    <span className={`font-semibold ${getConfidenceColor(modelData.avg_confidence)}`}>
                      {modelData.avg_confidence.toFixed(1)}%
                    </span>
                  </div>
                )}

                {/* Model-specific metrics */}
                {modelName === 'bill_parsing' && (
                  <>
                    <div className="flex justify-between items-center">
                      <span className="text-gray-600 text-sm">Avg OCR Confidence</span>
                      <span className={`font-semibold ${getConfidenceColor(modelData.avg_ocr_confidence)}`}>
                        {modelData.avg_ocr_confidence.toFixed(1)}%
                      </span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-gray-600 text-sm">Avg Items Found</span>
                      <span className="font-semibold text-gray-800">
                        {modelData.avg_items_extracted.toFixed(1)}
                      </span>
                    </div>
                  </>
                )}
              </div>

              {/* Progress bar */}
              <div className="mt-4">
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className={`h-2 rounded-full ${
                      modelData.success_rate >= 90 ? 'bg-green-500' :
                      modelData.success_rate >= 70 ? 'bg-yellow-500' : 'bg-red-500'
                    }`}
                    style={{ width: `${Math.min(modelData.success_rate, 100)}%` }}
                  />
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Summary Stats */}
      <div className="mt-8 bg-gradient-to-br from-blue-50 to-purple-50 rounded-xl p-6 border-2 border-blue-200">
        <h3 className="text-xl font-bold text-gray-800 mb-4">System Overview</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="text-center">
            <div className="text-2xl font-bold text-blue-600">
              {Object.values(metrics.models).filter(m => !m.error).length}
            </div>
            <div className="text-sm text-gray-600">Active Models</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-green-600">
              {Object.values(metrics.models).reduce((sum, m) => sum + (m.total_requests || 0), 0)}
            </div>
            <div className="text-sm text-gray-600">Total Requests</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-purple-600">
              {Object.values(metrics.models).reduce((sum, m) => sum + (m.success_rate || 0), 0) / Object.values(metrics.models).filter(m => !m.error).length || 0}%
            </div>
            <div className="text-sm text-gray-600">Avg Success Rate</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-orange-600">
              {Object.values(metrics.models).reduce((sum, m) => sum + (m.avg_confidence || 0), 0) / Object.values(metrics.models).filter(m => !m.error).length || 0}%
            </div>
            <div className="text-sm text-gray-600">Avg Confidence</div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ModelAccuracyDashboard;
