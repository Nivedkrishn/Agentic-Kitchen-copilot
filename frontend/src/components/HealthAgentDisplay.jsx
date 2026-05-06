import { Heart, Activity, Apple, TrendingUp, CheckCircle } from 'lucide-react';
import HealthCard from './HealthCard';

const HealthAgentDisplay = ({ healthData, recipeName }) => {
  if (!healthData) return null;

  return (
    <div className="mt-4 fade-in">
      <div className="bg-gradient-to-br from-red-50 via-pink-50 to-rose-50 border-2 border-red-200 rounded-2xl p-6 shadow-xl">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-3">
            <div className="bg-gradient-to-br from-red-500 to-pink-500 p-3 rounded-xl shadow-lg">
              <Heart className="w-7 h-7 text-white" />
            </div>
            <div>
              <h3 className="text-2xl font-bold text-gray-800 flex items-center space-x-2">
                <span>Health Analysis</span>
                <Activity className="w-6 h-6 text-red-500" />
              </h3>
              {recipeName && (
                <p className="text-sm text-gray-600 mt-1">Nutritional information for {recipeName}</p>
              )}
            </div>
          </div>
          <div className="flex items-center gap-2 px-3 py-1.5 bg-green-50 border border-green-200 rounded-xl">
            <CheckCircle className="w-4 h-4 text-green-600" />
            <span className="text-sm font-medium text-green-700">Logged to Dashboard</span>
          </div>
        </div>

        <HealthCard healthData={healthData} />

        {/* Additional Health Insights */}
        {healthData.macros && (
          <div className="mt-6 bg-white/70 rounded-xl p-5 border border-red-100">
            <h4 className="font-bold text-gray-800 mb-3 flex items-center space-x-2">
              <TrendingUp className="w-5 h-5 text-red-500" />
              <span>Health Insights</span>
            </h4>
            <div className="space-y-2 text-sm text-gray-700">
              {healthData.calories_per_serving > 0 && (
                <div className="flex items-center justify-between p-2 bg-red-50 rounded-lg">
                  <span>Calorie Density:</span>
                  <span className="font-semibold">
                    {healthData.calories_per_serving < 300 ? 'Low' : 
                     healthData.calories_per_serving < 500 ? 'Moderate' : 'High'}
                  </span>
                </div>
              )}
              {healthData.macros.protein > 0 && (
                <div className="flex items-center justify-between p-2 bg-blue-50 rounded-lg">
                  <span>Protein Content:</span>
                  <span className="font-semibold">
                    {healthData.macros.protein > 20 ? 'High Protein' : 'Moderate Protein'}
                  </span>
                </div>
              )}
              {healthData.fiber > 0 && (
                <div className="flex items-center justify-between p-2 bg-green-50 rounded-lg">
                  <span>Fiber Content:</span>
                  <span className="font-semibold">
                    {healthData.fiber > 5 ? 'High Fiber' : 'Moderate Fiber'}
                  </span>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default HealthAgentDisplay;
