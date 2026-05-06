import { RefreshCw, Sparkles } from 'lucide-react';

const SubstitutionCard = ({ substitutions }) => {
  if (!substitutions || substitutions.length === 0) return null;

  return (
    <div className="mt-4 border-t border-gray-200 pt-4 fade-in">
      <div className="bg-gradient-to-br from-purple-50 to-pink-50 border-2 border-purple-200 rounded-xl p-5 shadow-lg">
        <div className="flex items-center space-x-2 mb-4">
          <div className="bg-gradient-to-br from-purple-500 to-pink-500 p-2 rounded-lg">
            <RefreshCw className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="font-bold text-lg text-purple-800 flex items-center space-x-2">
              <Sparkles className="w-5 h-5" />
              <span>Ingredient Substitutions</span>
            </h3>
            <p className="text-sm text-purple-600">Smart alternatives for missing ingredients</p>
          </div>
        </div>

        <div className="space-y-4">
          {substitutions.map((sub, idx) => (
            <div
              key={idx}
              className="bg-white rounded-lg p-4 border border-purple-100 shadow-sm hover:shadow-md transition-shadow"
            >
              <div className="flex items-start space-x-3">
                <div className="flex-shrink-0 mt-1">
                  <div className="w-8 h-8 bg-gradient-to-br from-purple-400 to-pink-400 rounded-full flex items-center justify-center">
                    <span className="text-white font-bold text-sm">{idx + 1}</span>
                  </div>
                </div>
                <div className="flex-1">
                  <div className="mb-2">
                    <span className="text-gray-600">Missing: </span>
                    <span className="font-semibold text-red-600 line-through">
                      {sub.missing || sub.missing_ingredient}
                    </span>
                  </div>
                  <div>
                    <span className="text-gray-600">Substitute with: </span>
                    <div className="mt-2 space-y-1">
                      {sub.substitute_with?.map((option, optIdx) => (
                        <div
                          key={optIdx}
                          className="flex items-center space-x-2 bg-green-50 border border-green-200 rounded-lg p-2"
                        >
                          <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                          <span className="font-medium text-green-800">
                            {typeof option === 'string' 
                              ? option 
                              : `${option.name || 'Ingredient'} ${option.ratio ? `(${option.ratio})` : ''}`}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default SubstitutionCard;
