import { useState, useEffect } from 'react';
import { MessageSquare, User, Bot, Clock, TrendingUp, Brain, Heart, Activity } from 'lucide-react';
import { getConversationHistory, getUserProfile } from '../services/api';

const ConversationHistory = () => {
  const [history, setHistory] = useState([]);
  const [userProfile, setUserProfile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState('history');

  const fetchData = async () => {
    setLoading(true);
    setError('');
    try {
      const userId = 'anonymous'; // You can make this dynamic with user authentication
      const [historyResponse, profileResponse] = await Promise.all([
        getConversationHistory(userId, 20, 30),
        getUserProfile(userId)
      ]);
      
      setHistory(historyResponse.data.history || []);
      setUserProfile(profileResponse.data);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Failed to load conversation data');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const getIntentIcon = (intent) => {
    const iconMap = {
      'recipe_generation': <Heart className="w-4 h-4" />,
      'health_analysis': <Activity className="w-4 h-4" />,
      'shopping_comparison': <TrendingUp className="w-4 h-4" />,
      'inventory_update': <Brain className="w-4 h-4" />,
      'expiry_check': <Clock className="w-4 h-4" />
    };
    return iconMap[intent] || <MessageSquare className="w-4 h-4" />;
  };

  const getIntentColor = (intent) => {
    const colorMap = {
      'recipe_generation': 'text-pink-600 bg-pink-50',
      'health_analysis': 'text-green-600 bg-green-50',
      'shopping_comparison': 'text-blue-600 bg-blue-50',
      'inventory_update': 'text-purple-600 bg-purple-50',
      'expiry_check': 'text-orange-600 bg-orange-50'
    };
    return colorMap[intent] || 'text-gray-600 bg-gray-50';
  };

  const formatTimestamp = (timestamp) => {
    return new Date(timestamp).toLocaleString();
  };

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto p-6">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
          <span className="ml-3 text-gray-600">Loading conversation history...</span>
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

  return (
    <div className="max-w-7xl mx-auto p-6">
      <div className="mb-8">
        <div className="flex items-center space-x-4 mb-6">
          <div className="bg-gradient-to-br from-blue-500 to-purple-500 p-3 rounded-xl shadow-lg">
            <MessageSquare className="w-8 h-8 text-white" />
          </div>
          <div>
            <h2 className="text-4xl font-bold gradient-text">Conversation History</h2>
            <p className="text-gray-600 text-lg">Your AI kitchen assistant conversations and preferences</p>
          </div>
        </div>

        {/* User Profile Summary */}
        {userProfile && (
          <div className="bg-gradient-to-br from-blue-50 to-purple-50 rounded-xl p-6 border-2 border-blue-200 mb-6">
            <h3 className="text-xl font-bold text-gray-800 mb-4 flex items-center space-x-2">
              <User className="w-6 h-6" />
              <span>User Profile</span>
            </h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="text-center">
                <div className="text-2xl font-bold text-blue-600">
                  {userProfile.profile?.total_conversations || 0}
                </div>
                <div className="text-sm text-gray-600">Total Conversations</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-green-600">
                  {userProfile.profile?.cooking_skill || 'Beginner'}
                </div>
                <div className="text-sm text-gray-600">Cooking Skill</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-purple-600">
                  {userProfile.profile?.family_size || 1}
                </div>
                <div className="text-sm text-gray-600">Family Size</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-orange-600">
                  {userProfile.conversation_stats?.avg_response_time_ms || 0}ms
                </div>
                <div className="text-sm text-gray-600">Avg Response Time</div>
              </div>
            </div>
            
            {/* Dietary Information */}
            {(userProfile.profile?.dietary_restrictions?.length > 0 || userProfile.profile?.favorite_foods?.length > 0) && (
              <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
                {userProfile.profile?.dietary_restrictions?.length > 0 && (
                  <div className="bg-white rounded-lg p-3 border border-gray-200">
                    <div className="text-sm font-medium text-gray-700 mb-2">Dietary Restrictions:</div>
                    <div className="flex flex-wrap gap-2">
                      {userProfile.profile.dietary_restrictions.map((restriction, idx) => (
                        <span key={idx} className="px-2 py-1 bg-red-100 text-red-700 rounded-full text-xs">
                          {restriction}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
                {userProfile.profile?.favorite_foods?.length > 0 && (
                  <div className="bg-white rounded-lg p-3 border border-gray-200">
                    <div className="text-sm font-medium text-gray-700 mb-2">Favorite Foods:</div>
                    <div className="flex flex-wrap gap-2">
                      {userProfile.profile.favorite_foods.slice(0, 5).map((food, idx) => (
                        <span key={idx} className="px-2 py-1 bg-green-100 text-green-700 rounded-full text-xs">
                          {food}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {/* Tabs */}
        <div className="flex space-x-2 bg-white rounded-xl p-1 shadow-lg border border-gray-200 mb-6">
          <button
            onClick={() => setActiveTab('history')}
            className={`flex-1 px-4 py-2 font-semibold rounded-lg transition-all ${
              activeTab === 'history'
                ? 'bg-blue-500 text-white'
                : 'text-gray-600 hover:bg-gray-100'
            }`}
          >
            Conversation History
          </button>
          <button
            onClick={() => setActiveTab('stats')}
            className={`flex-1 px-4 py-2 font-semibold rounded-lg transition-all ${
              activeTab === 'stats'
                ? 'bg-blue-500 text-white'
                : 'text-gray-600 hover:bg-gray-100'
            }`}
          >
            Statistics
          </button>
        </div>
      </div>

      {/* Tab Content */}
      {activeTab === 'history' && (
        <div className="space-y-4">
          {history.length === 0 ? (
            <div className="bg-gray-50 border-2 border-gray-200 rounded-xl p-8 text-center">
              <MessageSquare className="w-16 h-16 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-600 text-lg">No conversation history found</p>
              <p className="text-gray-500 text-sm mt-2">Start chatting with the AI kitchen assistant to see your conversations here!</p>
            </div>
          ) : (
            history.map((conv, idx) => (
              <div key={conv.id || idx} className="bg-white rounded-xl border-2 border-gray-200 shadow-lg hover:shadow-xl transition-shadow">
                <div className="p-6">
                  {/* Header */}
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center space-x-3">
                      <div className={`p-2 rounded-lg ${getIntentColor(conv.intent)}`}>
                        {getIntentIcon(conv.intent)}
                      </div>
                      <div>
                        <div className="font-semibold text-gray-800 capitalize">
                          {conv.intent?.replace('_', ' ') || 'Unknown Intent'}
                        </div>
                        <div className="text-sm text-gray-500 flex items-center space-x-2">
                          <Clock className="w-3 h-3" />
                          <span>{formatTimestamp(conv.timestamp)}</span>
                          {conv.response_time_ms && (
                            <>
                              <span>•</span>
                              <span>{conv.response_time_ms}ms</span>
                            </>
                          )}
                        </div>
                      </div>
                    </div>
                    {conv.conversation_quality && (
                      <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                        conv.conversation_quality === 'excellent' ? 'bg-green-100 text-green-700' :
                        conv.conversation_quality === 'good' ? 'bg-blue-100 text-blue-700' :
                        'bg-gray-100 text-gray-700'
                      }`}>
                        {conv.conversation_quality}
                      </span>
                    )}
                  </div>

                  {/* Conversation Content */}
                  <div className="space-y-4">
                    {/* User Query */}
                    <div className="flex items-start space-x-3">
                      <div className="flex-shrink-0 w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center">
                        <User className="w-4 h-4 text-white" />
                      </div>
                      <div className="flex-1">
                        <div className="bg-blue-50 rounded-lg p-4 border border-blue-200">
                          <p className="text-gray-800">{conv.query}</p>
                        </div>
                      </div>
                    </div>

                    {/* AI Response */}
                    <div className="flex items-start space-x-3">
                      <div className="flex-shrink-0 w-8 h-8 bg-green-500 rounded-full flex items-center justify-center">
                        <Bot className="w-4 h-4 text-white" />
                      </div>
                      <div className="flex-1">
                        <div className="bg-green-50 rounded-lg p-4 border border-green-200">
                          <p className="text-gray-800 whitespace-pre-wrap">{conv.response}</p>
                        </div>
                      </div>
                    </div>

                    {/* Context Summary */}
                    {conv.context_summary && (
                      <div className="bg-gray-50 rounded-lg p-3 border border-gray-200">
                        <p className="text-sm text-gray-600">
                          <span className="font-medium">Context:</span> {conv.context_summary}
                        </p>
                      </div>
                    )}

                    {/* Entities */}
                    {conv.entities && Object.keys(conv.entities).length > 0 && (
                      <div className="flex flex-wrap gap-2">
                        {conv.entities.foods?.map((food, idx) => (
                          <span key={idx} className="px-2 py-1 bg-orange-100 text-orange-700 rounded-full text-xs">
                            🍽️ {food}
                          </span>
                        ))}
                        {conv.entities.dietary_preferences?.map((pref, idx) => (
                          <span key={idx} className="px-2 py-1 bg-purple-100 text-purple-700 rounded-full text-xs">
                            🥗 {pref}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      )}

      {activeTab === 'stats' && userProfile && (
        <div className="space-y-6">
          {/* Conversation Statistics */}
          <div className="bg-white rounded-xl border-2 border-gray-200 shadow-lg p-6">
            <h3 className="text-xl font-bold text-gray-800 mb-4">Conversation Statistics</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h4 className="font-semibold text-gray-700 mb-3">Most Common Intents</h4>
                <div className="space-y-2">
                  {userProfile.conversation_stats?.most_common_intents?.map(([intent, count], idx) => (
                    <div key={idx} className="flex justify-between items-center">
                      <span className="text-gray-600 capitalize">{intent.replace('_', ' ')}</span>
                      <span className="font-semibold text-gray-800">{count} times</span>
                    </div>
                  ))}
                </div>
              </div>
              <div>
                <h4 className="font-semibold text-gray-700 mb-3">Most Mentioned Foods</h4>
                <div className="space-y-2">
                  {userProfile.conversation_stats?.most_mentioned_foods?.map(([food, count], idx) => (
                    <div key={idx} className="flex justify-between items-center">
                      <span className="text-gray-600">{food}</span>
                      <span className="font-semibold text-gray-800">{count} times</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* Recent Activity */}
          <div className="bg-white rounded-xl border-2 border-gray-200 shadow-lg p-6">
            <h3 className="text-xl font-bold text-gray-800 mb-4">Recent Activity</h3>
            <div className="space-y-3">
              {userProfile.recent_conversations?.map((conv, idx) => (
                <div key={idx} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div className="flex items-center space-x-3">
                    <div className={`p-1 rounded ${getIntentColor(conv.intent)}`}>
                      {getIntentIcon(conv.intent)}
                    </div>
                    <div>
                      <p className="text-gray-800 text-sm">{conv.query}</p>
                      <p className="text-gray-500 text-xs">{formatTimestamp(conv.timestamp)}</p>
                    </div>
                  </div>
                  <span className={`px-2 py-1 rounded-full text-xs ${
                    conv.quality === 'excellent' ? 'bg-green-100 text-green-700' :
                    conv.quality === 'good' ? 'bg-blue-100 text-blue-700' :
                    'bg-gray-100 text-gray-700'
                  }`}>
                    {conv.quality || 'good'}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ConversationHistory;
