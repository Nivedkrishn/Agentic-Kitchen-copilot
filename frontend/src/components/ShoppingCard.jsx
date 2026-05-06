import { ShoppingCart, IndianRupee, TrendingDown } from 'lucide-react';

const ShoppingCard = ({ shoppingData }) => {
  if (!shoppingData) return null;

  const shopping = typeof shoppingData === 'object' ? shoppingData : {};
  const bestOption = shopping.best_option || shoppingData.best_option || 'N/A';
  const totalCost = shopping.total_cost || shoppingData.total_cost || 0;

  return (
    <div className="mt-4 fade-in">
      <div className="bg-gradient-to-br from-green-50 to-emerald-50 border-2 border-green-200 rounded-2xl p-5 shadow-lg">
        <div className="flex items-center space-x-3 mb-4">
          <div className="bg-gradient-to-br from-green-500 to-emerald-500 p-2 rounded-xl shadow-md">
            <ShoppingCart className="w-6 h-6 text-white" />
          </div>
          <div>
            <h3 className="font-bold text-xl text-gray-800 flex items-center space-x-2">
              <span>Shopping Recommendations</span>
              <TrendingDown className="w-5 h-5 text-green-600" />
            </h3>
          </div>
        </div>

        <div className="bg-white/70 rounded-xl p-5 border border-green-100 shadow-sm">
          <div className="space-y-4">
            <div className="flex items-center justify-between p-3 bg-gradient-to-r from-green-100 to-emerald-100 rounded-lg">
              <span className="text-gray-700 font-semibold">Best Platform:</span>
              <span className="text-green-700 font-bold text-lg bg-white px-4 py-2 rounded-lg shadow-sm">
                {bestOption}
              </span>
            </div>
            {totalCost > 0 && (
              <div className="flex items-center justify-between p-3 bg-gradient-to-r from-green-100 to-emerald-100 rounded-lg">
                <span className="text-gray-700 font-semibold">Total Cost:</span>
                <div className="flex items-center space-x-1 bg-white px-4 py-2 rounded-lg shadow-sm">
                  <IndianRupee className="w-5 h-5 text-green-600" />
                  <span className="text-green-700 font-bold text-xl">{totalCost.toFixed(2)}</span>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ShoppingCard;
