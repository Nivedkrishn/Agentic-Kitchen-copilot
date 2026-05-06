import { useState, useEffect, useCallback } from 'react';
import { Heart, Activity, TrendingUp, Apple, Calendar, Target, Loader2, RefreshCw } from 'lucide-react';
import { getNutritionHistory } from '../services/api';

const NutritionDashboard = () => {
  const [nutritionHistory, setNutritionHistory] = useState([]);
  const [selectedPeriod, setSelectedPeriod] = useState('7');
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState('');

  const computeSummary = (records) => {
    if (!records || records.length === 0) {
      setSummary(null);
      return;
    }
    const total = records.reduce(
      (acc, item) => ({
        calories: acc.calories + (item.calories || 0),
        protein: acc.protein + (item.protein || 0),
        carbs: acc.carbs + (item.carbs || 0),
        fat: acc.fat + (item.fat || 0),
      }),
      { calories: 0, protein: 0, carbs: 0, fat: 0 }
    );
    const count = records.length;
    const avg = {
      calories: Math.round(total.calories / count),
      protein: Math.round(total.protein / count),
      carbs: Math.round(total.carbs / count),
      fat: Math.round(total.fat / count),
    };
    setSummary({ total, avg, count });
  };

  const fetchNutrition = useCallback(async ({ showLoader = true } = {}) => {
    if (showLoader) setLoading(true);
    else setRefreshing(true);
    setError('');
    try {
      const response = await getNutritionHistory(Number(selectedPeriod));
      const records = response.records || [];
      setNutritionHistory(records);
      computeSummary(records);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Failed to load nutrition history.');
      setNutritionHistory([]);
      setSummary(null);
    } finally {
      if (showLoader) setLoading(false);
      else setRefreshing(false);
    }
  }, [selectedPeriod]);

  useEffect(() => {
    fetchNutrition({ showLoader: true });
  }, [fetchNutrition]);

  const dailyGoal = {
    calories: 2000,
    protein: 150,
    carbs: 250,
    fat: 65,
  };

  const calculatePercentage = (value, goal) => {
    return Math.min((value / goal) * 100, 100);
  };

  return (
    <div className="max-w-7xl mx-auto fade-in">
      <div className="mb-8">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-3">
            <div className="bg-gradient-to-br from-red-500 to-pink-500 p-3 rounded-xl shadow-lg">
              <Heart className="w-8 h-8 text-white" />
            </div>
            <div>
              <h2 className="text-4xl font-bold gradient-text">Nutrition Dashboard</h2>
              <p className="text-gray-600 text-lg">Track your nutritional intake and health metrics</p>
            </div>
          </div>
          <button
            onClick={() => fetchNutrition({ showLoader: false })}
            disabled={refreshing || loading}
            className="px-4 py-2 bg-white border-2 border-red-200 text-red-600 rounded-xl hover:bg-red-50 disabled:opacity-50 transition-all flex items-center gap-2 font-medium shadow-sm"
          >
            {refreshing ? <Loader2 className="w-4 h-4 animate-spin" /> : <RefreshCw className="w-4 h-4" />}
            Refresh
          </button>
        </div>

        {error && (
          <div className="mb-4 p-4 bg-red-50 border-2 border-red-200 rounded-xl text-red-700 text-sm font-medium">
            {error}
          </div>
        )}

        {/* Period Selector */}
        <div className="flex items-center space-x-4 bg-white/60 backdrop-blur-lg rounded-xl p-3 border border-orange-100 shadow-sm">
          <Calendar className="w-5 h-5 text-gray-600" />
          <span className="text-gray-700 font-medium">View last:</span>
          {['7', '14', '30'].map((days) => (
            <button
              key={days}
              onClick={() => setSelectedPeriod(days)}
              className={`px-4 py-2 rounded-lg font-medium transition-all ${
                selectedPeriod === days
                  ? 'gradient-bg text-white shadow-lg'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              {days} days
            </button>
          ))}
        </div>
      </div>

      {/* Summary Cards */}
      {summary && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          {/* Calories */}
          <div className="bg-gradient-to-br from-red-50 to-pink-50 border-2 border-red-200 rounded-2xl p-6 shadow-lg">
            <div className="flex items-center justify-between mb-4">
              <div className="bg-red-500 p-3 rounded-xl">
                <Activity className="w-6 h-6 text-white" />
              </div>
              <span className="text-sm text-gray-600 font-medium">Avg Daily</span>
            </div>
            <div className="mb-3">
              <div className="text-3xl font-bold text-red-700">{summary.avg.calories}</div>
              <div className="text-sm text-gray-600">kcal</div>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-gradient-to-r from-red-500 to-pink-500 h-2 rounded-full transition-all"
                style={{ width: `${calculatePercentage(summary.avg.calories, dailyGoal.calories)}%` }}
              ></div>
            </div>
            <div className="text-xs text-gray-600 mt-1">
              Goal: {dailyGoal.calories} kcal
            </div>
          </div>

          {/* Protein */}
          <div className="bg-gradient-to-br from-blue-50 to-cyan-50 border-2 border-blue-200 rounded-2xl p-6 shadow-lg">
            <div className="flex items-center justify-between mb-4">
              <div className="bg-blue-500 p-3 rounded-xl">
                <Target className="w-6 h-6 text-white" />
              </div>
              <span className="text-sm text-gray-600 font-medium">Avg Daily</span>
            </div>
            <div className="mb-3">
              <div className="text-3xl font-bold text-blue-700">{summary.avg.protein}g</div>
              <div className="text-sm text-gray-600">Protein</div>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-gradient-to-r from-blue-500 to-cyan-500 h-2 rounded-full transition-all"
                style={{ width: `${calculatePercentage(summary.avg.protein, dailyGoal.protein)}%` }}
              ></div>
            </div>
            <div className="text-xs text-gray-600 mt-1">
              Goal: {dailyGoal.protein}g
            </div>
          </div>

          {/* Carbs */}
          <div className="bg-gradient-to-br from-purple-50 to-pink-50 border-2 border-purple-200 rounded-2xl p-6 shadow-lg">
            <div className="flex items-center justify-between mb-4">
              <div className="bg-purple-500 p-3 rounded-xl">
                <Apple className="w-6 h-6 text-white" />
              </div>
              <span className="text-sm text-gray-600 font-medium">Avg Daily</span>
            </div>
            <div className="mb-3">
              <div className="text-3xl font-bold text-purple-700">{summary.avg.carbs}g</div>
              <div className="text-sm text-gray-600">Carbs</div>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-gradient-to-r from-purple-500 to-pink-500 h-2 rounded-full transition-all"
                style={{ width: `${calculatePercentage(summary.avg.carbs, dailyGoal.carbs)}%` }}
              ></div>
            </div>
            <div className="text-xs text-gray-600 mt-1">
              Goal: {dailyGoal.carbs}g
            </div>
          </div>

          {/* Fat */}
          <div className="bg-gradient-to-br from-yellow-50 to-amber-50 border-2 border-yellow-200 rounded-2xl p-6 shadow-lg">
            <div className="flex items-center justify-between mb-4">
              <div className="bg-yellow-500 p-3 rounded-xl">
                <TrendingUp className="w-6 h-6 text-white" />
              </div>
              <span className="text-sm text-gray-600 font-medium">Avg Daily</span>
            </div>
            <div className="mb-3">
              <div className="text-3xl font-bold text-yellow-700">{summary.avg.fat}g</div>
              <div className="text-sm text-gray-600">Fat</div>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-gradient-to-r from-yellow-500 to-amber-500 h-2 rounded-full transition-all"
                style={{ width: `${calculatePercentage(summary.avg.fat, dailyGoal.fat)}%` }}
              ></div>
            </div>
            <div className="text-xs text-gray-600 mt-1">
              Goal: {dailyGoal.fat}g
            </div>
          </div>
        </div>
      )}

      {/* Nutrition History */}
      <div className="glass-effect-strong rounded-3xl shadow-2xl p-8 border-2 border-orange-100">
        <h3 className="text-2xl font-bold text-gray-800 mb-6 flex items-center space-x-2">
          <Calendar className="w-6 h-6 text-orange-500" />
          <span>Recent Nutrition Records</span>
        </h3>

        {loading ? (
          <div className="text-center py-12">
            <Loader2 className="w-12 h-12 text-red-400 animate-spin mx-auto mb-4" />
            <p className="text-gray-500 text-sm">Loading nutrition records...</p>
          </div>
        ) : nutritionHistory.length === 0 ? (
          <div className="text-center py-12">
            <Heart className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-600 text-lg">No nutrition records yet</p>
            <p className="text-gray-500 text-sm mt-2">
              Ask about a recipe in Chat, then click <strong>OK – Log to Dashboard</strong> to track nutrition!
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            {nutritionHistory.map((record) => (
              <div
                key={record.id}
                className="bg-white rounded-xl p-5 border-2 border-gray-100 shadow-md hover:shadow-lg transition-all fade-in"
              >
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <h4 className="text-lg font-bold text-gray-800">{record.recipe_name}</h4>
                    <p className="text-sm text-gray-600">{record.date}</p>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold text-red-600">{record.calories}</div>
                    <div className="text-xs text-gray-500">kcal</div>
                  </div>
                </div>
                <div className="grid grid-cols-3 gap-4">
                  <div className="bg-blue-50 p-3 rounded-lg border border-blue-100">
                    <div className="text-xs text-blue-600 font-medium mb-1">Protein</div>
                    <div className="text-blue-800 font-bold">{record.protein}g</div>
                  </div>
                  <div className="bg-purple-50 p-3 rounded-lg border border-purple-100">
                    <div className="text-xs text-purple-600 font-medium mb-1">Carbs</div>
                    <div className="text-purple-800 font-bold">{record.carbs}g</div>
                  </div>
                  <div className="bg-yellow-50 p-3 rounded-lg border border-yellow-100">
                    <div className="text-xs text-yellow-600 font-medium mb-1">Fat</div>
                    <div className="text-yellow-800 font-bold">{record.fat}g</div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Health Tips */}
      <div className="mt-8 bg-gradient-to-br from-green-50 to-emerald-50 border-2 border-green-200 rounded-2xl p-6 shadow-lg">
        <h3 className="text-xl font-bold text-green-800 mb-4 flex items-center space-x-2">
          <Apple className="w-6 h-6" />
          <span>Health Tips</span>
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="bg-white p-4 rounded-lg border border-green-100">
            <p className="text-sm text-gray-700">
              💡 <strong>Balanced Diet:</strong> Aim for a mix of proteins, carbs, and healthy fats in each meal.
            </p>
          </div>
          <div className="bg-white p-4 rounded-lg border border-green-100">
            <p className="text-sm text-gray-700">
              💡 <strong>Portion Control:</strong> Pay attention to serving sizes to maintain your calorie goals.
            </p>
          </div>
          <div className="bg-white p-4 rounded-lg border border-green-100">
            <p className="text-sm text-gray-700">
              💡 <strong>Hydration:</strong> Drink plenty of water throughout the day for optimal health.
            </p>
          </div>
          <div className="bg-white p-4 rounded-lg border border-green-100">
            <p className="text-sm text-gray-700">
              💡 <strong>Regular Tracking:</strong> Monitor your nutrition regularly to stay on track with your goals.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default NutritionDashboard;
