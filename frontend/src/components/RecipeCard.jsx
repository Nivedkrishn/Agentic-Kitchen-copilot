import { Clock, Users, ChefHat, Sparkles } from 'lucide-react';

const RecipeCard = ({ recipeData }) => {
  if (!recipeData) return null;

  const recipe = typeof recipeData === 'object' ? recipeData : {};
  const name = recipe.name || recipeData.name || 'Recipe';
  const ingredients = recipe.ingredients || recipeData.ingredients || [];
  const instructions = recipe.instructions || recipeData.instructions || [];
  const cookingTime = recipe.cooking_time || recipeData.cooking_time || 'N/A';
  const servings = recipe.servings || recipeData.servings || 0;
  const missingIngredients = recipe.missing_ingredients || recipeData.missing_ingredients || [];

  return (
    <div className="mt-4 fade-in">
      <div className="bg-gradient-to-br from-orange-50 to-amber-50 border-2 border-orange-200 rounded-2xl p-5 shadow-lg">
        <div className="flex items-center space-x-3 mb-4">
          <div className="bg-gradient-to-br from-orange-500 to-amber-500 p-2 rounded-xl shadow-md">
            <ChefHat className="w-6 h-6 text-white" />
          </div>
          <div>
            <h3 className="font-bold text-xl text-gray-800 flex items-center space-x-2">
              <span>{name}</span>
              <Sparkles className="w-5 h-5 text-amber-500" />
            </h3>
          </div>
        </div>

        {/* Recipe Info */}
        <div className="flex items-center space-x-4 mb-5 p-3 bg-white/60 rounded-lg">
          {cookingTime !== 'N/A' && (
            <div className="flex items-center space-x-2 text-sm">
              <Clock className="w-4 h-4 text-orange-600" />
              <span className="font-medium text-gray-700">{cookingTime}</span>
            </div>
          )}
          {servings > 0 && (
            <div className="flex items-center space-x-2 text-sm">
              <Users className="w-4 h-4 text-orange-600" />
              <span className="font-medium text-gray-700">{servings} servings</span>
            </div>
          )}
        </div>

        {/* Ingredients */}
        {ingredients.length > 0 && (
          <div className="mb-5">
            <h4 className="font-bold text-gray-800 mb-3 flex items-center space-x-2">
              <span className="w-1 h-5 bg-orange-500 rounded"></span>
              <span>Ingredients</span>
            </h4>
            <div className="bg-white/70 rounded-lg p-4 border border-orange-100">
              <ul className="grid grid-cols-1 md:grid-cols-2 gap-2">
                {ingredients.map((ing, idx) => (
                  <li key={idx} className="flex items-center space-x-2 text-sm text-gray-700">
                    <div className="w-1.5 h-1.5 bg-orange-500 rounded-full"></div>
                    <span>{typeof ing === 'string' ? ing : `${ing.amount || ''} ${ing.name || ing}`}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        )}

        {/* Missing Ingredients */}
        {missingIngredients.length > 0 && (
          <div className="mb-5 p-4 bg-yellow-50 border-2 border-yellow-300 rounded-xl shadow-sm">
            <h4 className="font-bold text-yellow-800 mb-3 flex items-center space-x-2">
              <span>⚠️</span>
              <span>Missing Ingredients</span>
            </h4>
            <ul className="space-y-2">
              {missingIngredients.map((ing, idx) => (
                <li key={idx} className="flex items-center space-x-2 text-sm text-yellow-700 bg-white/50 p-2 rounded-lg">
                  <div className="w-2 h-2 bg-yellow-500 rounded-full"></div>
                  <span>{typeof ing === 'string' ? ing : `${ing.quantity || ''} ${ing.name || ing}`}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Instructions */}
        {instructions.length > 0 && (
          <div>
            <h4 className="font-bold text-gray-800 mb-3 flex items-center space-x-2">
              <span className="w-1 h-5 bg-orange-500 rounded"></span>
              <span>Cooking Instructions</span>
            </h4>
            <div className="bg-white/70 rounded-lg p-4 border border-orange-100 space-y-3">
              {instructions.map((step, idx) => (
                <div key={idx} className="flex items-start space-x-3">
                  <div className="flex-shrink-0 w-6 h-6 bg-gradient-to-br from-orange-500 to-amber-500 text-white rounded-full flex items-center justify-center text-xs font-bold shadow-sm">
                    {idx + 1}
                  </div>
                  <p className="text-sm text-gray-700 leading-relaxed pt-0.5">{step}</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default RecipeCard;
