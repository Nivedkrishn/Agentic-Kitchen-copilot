import { Heart, Activity, Apple } from 'lucide-react';

const HealthCard = ({ healthData }) => {
  if (!healthData) return null;

  const health = typeof healthData === 'object' ? healthData : {};
  const calories = health.calories_per_serving || healthData.calories_per_serving || 0;
  const macros = health.macros || healthData.macros || {};
  const dietaryNotes = health.dietary_notes || healthData.dietary_notes || '';
  const fiber = health.fiber || healthData.fiber || 0;
  const sugar = health.sugar || healthData.sugar || 0;
  const sodium = health.sodium || healthData.sodium || 0;

  return (
    <div className="mt-4 fade-in">
      <div className="bg-gradient-to-br from-red-50 to-pink-50 border-2 border-red-200 rounded-2xl p-5 shadow-lg">
        <div className="flex items-center space-x-3 mb-4">
          <div className="bg-gradient-to-br from-red-500 to-pink-500 p-2 rounded-xl shadow-md">
            <Heart className="w-6 h-6 text-white" />
          </div>
          <div>
            <h3 className="font-bold text-xl text-gray-800 flex items-center space-x-2">
              <span>Nutritional Information</span>
              <Apple className="w-5 h-5 text-red-500" />
            </h3>
          </div>
        </div>

        <div className="bg-white/70 rounded-xl p-5 border border-red-100 shadow-sm space-y-4">
          {calories > 0 && (
            <div className="p-4 bg-gradient-to-r from-red-100 to-pink-100 rounded-lg border border-red-200">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <Activity className="w-5 h-5 text-red-600" />
                  <span className="font-semibold text-gray-700">Calories per serving:</span>
                </div>
                <span className="text-red-700 font-bold text-xl bg-white px-4 py-2 rounded-lg shadow-sm">
                  {calories.toFixed(0)} kcal
                </span>
              </div>
            </div>
          )}

          {Object.keys(macros).length > 0 && (
            <div>
              <h4 className="font-bold text-gray-800 mb-3 flex items-center space-x-2">
                <span className="w-1 h-5 bg-red-500 rounded"></span>
                <span>Macronutrients</span>
              </h4>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                {macros.protein !== undefined && (
                  <div className="bg-gradient-to-br from-blue-50 to-blue-100 p-3 rounded-lg border border-blue-200">
                    <div className="text-xs text-blue-600 font-medium mb-1">Protein</div>
                    <div className="text-blue-800 font-bold text-lg">{macros.protein}g</div>
                  </div>
                )}
                {macros.carbohydrates !== undefined && (
                  <div className="bg-gradient-to-br from-purple-50 to-purple-100 p-3 rounded-lg border border-purple-200">
                    <div className="text-xs text-purple-600 font-medium mb-1">Carbs</div>
                    <div className="text-purple-800 font-bold text-lg">{macros.carbohydrates}g</div>
                  </div>
                )}
                {macros.fat !== undefined && (
                  <div className="bg-gradient-to-br from-yellow-50 to-yellow-100 p-3 rounded-lg border border-yellow-200">
                    <div className="text-xs text-yellow-600 font-medium mb-1">Fat</div>
                    <div className="text-yellow-800 font-bold text-lg">{macros.fat}g</div>
                  </div>
                )}
              </div>
            </div>
          )}

          {(fiber > 0 || sugar > 0 || sodium > 0) && (
            <div>
              <h4 className="font-bold text-gray-800 mb-3 flex items-center space-x-2">
                <span className="w-1 h-5 bg-red-500 rounded"></span>
                <span>Additional Nutrients</span>
              </h4>
              <div className="grid grid-cols-3 gap-2">
                {fiber > 0 && (
                  <div className="bg-green-50 p-2 rounded-lg border border-green-200 text-center">
                    <div className="text-xs text-green-600 font-medium">Fiber</div>
                    <div className="text-green-700 font-bold">{fiber}g</div>
                  </div>
                )}
                {sugar > 0 && (
                  <div className="bg-pink-50 p-2 rounded-lg border border-pink-200 text-center">
                    <div className="text-xs text-pink-600 font-medium">Sugar</div>
                    <div className="text-pink-700 font-bold">{sugar}g</div>
                  </div>
                )}
                {sodium > 0 && (
                  <div className="bg-orange-50 p-2 rounded-lg border border-orange-200 text-center">
                    <div className="text-xs text-orange-600 font-medium">Sodium</div>
                    <div className="text-orange-700 font-bold">{sodium}mg</div>
                  </div>
                )}
              </div>
            </div>
          )}

          {dietaryNotes && (
            <div className="mt-4 pt-4 border-t border-red-200">
              <p className="text-sm text-gray-700 italic bg-red-50 p-3 rounded-lg border border-red-100">
                💡 {dietaryNotes}
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default HealthCard;
