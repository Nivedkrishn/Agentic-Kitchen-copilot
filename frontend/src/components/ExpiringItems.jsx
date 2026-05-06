import { useState, useEffect } from 'react';
import { Clock, AlertTriangle, RefreshCw, Loader2, CheckCircle2, Sparkles } from 'lucide-react';
import { getExpiringItems } from '../services/api';

const ExpiringItems = () => {
  const [expiringData, setExpiringData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchExpiringItems = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getExpiringItems();
      setExpiringData(data);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Failed to fetch expiring items');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchExpiringItems();
  }, []);

  const expiredItems = expiringData?.expired_items || [];
  const expiringSoon = expiringData?.expiring_soon || [];

  return (
    <div className="max-w-4xl mx-auto fade-in">
      <div className="glass-effect-strong rounded-3xl shadow-2xl p-8 border-2 border-orange-100">
        <div className="flex items-center justify-between mb-8">
          <div>
            <div className="flex items-center space-x-3 mb-2">
              <div className="bg-gradient-to-br from-orange-500 to-amber-500 p-2 rounded-xl shadow-lg">
                <Clock className="w-6 h-6 text-white" />
              </div>
              <h2 className="text-4xl font-bold gradient-text flex items-center space-x-2">
                <span>Expiring Items</span>
                <Sparkles className="w-6 h-6 text-amber-500" />
              </h2>
            </div>
            <p className="text-gray-600 text-lg ml-14">Items that are expired or expiring soon</p>
          </div>
          <button
            onClick={fetchExpiringItems}
            disabled={loading}
            className="px-6 py-3 gradient-bg gradient-bg-hover text-white rounded-xl hover:shadow-xl disabled:opacity-50 transition-all duration-200 flex items-center space-x-2 font-semibold shadow-lg transform hover:scale-105"
          >
            {loading ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <RefreshCw className="w-5 h-5" />
            )}
            <span>Refresh</span>
          </button>
        </div>

        {loading && (
          <div className="text-center py-16">
            <Loader2 className="w-16 h-16 animate-spin text-orange-500 mx-auto mb-4" />
            <p className="text-gray-600 text-lg font-medium">Loading expiring items...</p>
          </div>
        )}

        {error && (
          <div className="bg-red-50 border-2 border-red-300 rounded-xl p-5 mb-6 shadow-lg fade-in">
            <div className="flex items-center space-x-3">
              <AlertTriangle className="w-6 h-6 text-red-600 flex-shrink-0" />
              <p className="text-red-800 font-medium">{error}</p>
            </div>
          </div>
        )}

        {!loading && !error && (
          <div className="space-y-6">
            {/* Expired Items */}
            {expiredItems.length > 0 ? (
              <div className="bg-gradient-to-br from-red-50 to-pink-50 border-3 border-red-400 rounded-2xl p-6 shadow-xl fade-in">
                <div className="flex items-center space-x-3 mb-5">
                  <div className="bg-gradient-to-br from-red-500 to-pink-500 p-3 rounded-xl shadow-lg">
                    <AlertTriangle className="w-7 h-7 text-white" />
                  </div>
                  <h3 className="text-2xl font-bold text-red-800">Expired Items</h3>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {expiredItems.map((item, idx) => (
                    <div
                      key={idx}
                      className="bg-white rounded-xl p-4 border-2 border-red-200 shadow-md hover:shadow-lg transition-shadow fade-in"
                    >
                      <div className="flex items-center justify-between">
                        <div className="flex-1">
                          <p className="font-bold text-gray-800 text-lg mb-1">{item.item}</p>
                          <p className="text-sm text-gray-600">{item.quantity}</p>
                        </div>
                        <div className="text-right ml-4">
                          <div className="bg-red-100 px-4 py-2 rounded-lg border border-red-300">
                            <p className="text-red-700 font-bold text-sm">
                              {item.days_remaining < 0
                                ? `Expired ${Math.abs(item.days_remaining)} day${Math.abs(item.days_remaining) !== 1 ? 's' : ''} ago`
                                : 'Expired today'}
                            </p>
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              <div className="bg-gradient-to-br from-green-50 to-emerald-50 border-2 border-green-300 rounded-2xl p-8 text-center shadow-lg fade-in">
                <CheckCircle2 className="w-16 h-16 text-green-500 mx-auto mb-3" />
                <p className="text-green-800 font-bold text-xl">No expired items! 🎉</p>
                <p className="text-green-600 mt-2">Your inventory is fresh and ready to use.</p>
              </div>
            )}

            {/* Expiring Soon */}
            {expiringSoon.length > 0 ? (
              <div className="bg-gradient-to-br from-yellow-50 to-amber-50 border-3 border-yellow-400 rounded-2xl p-6 shadow-xl fade-in">
                <div className="flex items-center space-x-3 mb-5">
                  <div className="bg-gradient-to-br from-yellow-500 to-amber-500 p-3 rounded-xl shadow-lg">
                    <Clock className="w-7 h-7 text-white" />
                  </div>
                  <h3 className="text-2xl font-bold text-yellow-800">Expiring Soon (within 2 days)</h3>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {expiringSoon.map((item, idx) => (
                    <div
                      key={idx}
                      className="bg-white rounded-xl p-4 border-2 border-yellow-200 shadow-md hover:shadow-lg transition-shadow fade-in"
                    >
                      <div className="flex items-center justify-between">
                        <div className="flex-1">
                          <p className="font-bold text-gray-800 text-lg mb-1">{item.item}</p>
                          <p className="text-sm text-gray-600">{item.quantity}</p>
                        </div>
                        <div className="text-right ml-4">
                          <div className={`px-4 py-2 rounded-lg border ${
                            item.days_remaining === 0
                              ? 'bg-red-100 border-red-300'
                              : 'bg-yellow-100 border-yellow-300'
                          }`}>
                            <p className={`font-bold text-sm ${
                              item.days_remaining === 0 ? 'text-red-700' : 'text-yellow-700'
                            }`}>
                              {item.days_remaining === 0
                                ? 'Expires today!'
                                : item.days_remaining === 1
                                ? '1 day remaining'
                                : `${item.days_remaining} days remaining`}
                            </p>
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              <div className="bg-gradient-to-br from-green-50 to-emerald-50 border-2 border-green-300 rounded-2xl p-8 text-center shadow-lg fade-in">
                <CheckCircle2 className="w-16 h-16 text-green-500 mx-auto mb-3" />
                <p className="text-green-800 font-bold text-xl">No items expiring soon! 👍</p>
                <p className="text-green-600 mt-2">You're all set for the next few days.</p>
              </div>
            )}

            {/* Empty State */}
            {expiredItems.length === 0 && expiringSoon.length === 0 && (
              <div className="text-center py-16 fade-in">
                <div className="inline-flex items-center justify-center w-24 h-24 bg-gradient-to-br from-green-400 to-emerald-400 rounded-full mb-4 shadow-lg">
                  <Clock className="w-12 h-12 text-white" />
                </div>
                <p className="text-gray-700 text-2xl font-bold mb-2">No items are expiring soon!</p>
                <p className="text-gray-500 text-lg">Your inventory is all fresh and ready to use.</p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default ExpiringItems;
