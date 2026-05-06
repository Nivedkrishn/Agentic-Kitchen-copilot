import { Package, CheckCircle2, XCircle } from 'lucide-react';

const InventoryCard = ({ inventoryData }) => {
  if (!inventoryData) return null;

  const inventory = typeof inventoryData === 'object' ? inventoryData : {};
  const available = inventory.available || inventoryData.available || [];
  const missing = inventory.missing || inventoryData.missing || [];

  if (available.length === 0 && missing.length === 0) return null;

  return (
    <div className="mt-4 fade-in">
      <div className="bg-gradient-to-br from-blue-50 to-cyan-50 border-2 border-blue-200 rounded-2xl p-5 shadow-lg">
        <div className="flex items-center space-x-3 mb-4">
          <div className="bg-gradient-to-br from-blue-500 to-cyan-500 p-2 rounded-xl shadow-md">
            <Package className="w-6 h-6 text-white" />
          </div>
          <h3 className="font-bold text-xl text-gray-800">Inventory Status</h3>
        </div>

        {available.length > 0 && (
          <div className="mb-4 bg-green-50 border-2 border-green-300 rounded-xl p-4">
            <div className="flex items-center space-x-2 mb-3">
              <CheckCircle2 className="w-5 h-5 text-green-600" />
              <h4 className="font-bold text-green-800">Available Items</h4>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
              {available.map((item, idx) => (
                <div
                  key={idx}
                  className="flex items-center space-x-2 bg-white p-2 rounded-lg border border-green-200 shadow-sm"
                >
                  <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                  <span className="text-sm text-green-700 font-medium">
                    {typeof item === 'string' 
                      ? item 
                      : `${item.name || item.item || 'Item'} (${item.quantity || 'N/A'})`}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {missing.length > 0 && (
          <div className="bg-red-50 border-2 border-red-300 rounded-xl p-4">
            <div className="flex items-center space-x-2 mb-3">
              <XCircle className="w-5 h-5 text-red-600" />
              <h4 className="font-bold text-red-800">Missing Items</h4>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
              {missing.map((item, idx) => (
                <div
                  key={idx}
                  className="flex items-center space-x-2 bg-white p-2 rounded-lg border border-red-200 shadow-sm"
                >
                  <div className="w-2 h-2 bg-red-500 rounded-full"></div>
                  <span className="text-sm text-red-700 font-medium">
                    {typeof item === 'string' 
                      ? item 
                      : `${item.name || item.item || 'Item'} (${item.quantity || 'N/A'})`}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default InventoryCard;
