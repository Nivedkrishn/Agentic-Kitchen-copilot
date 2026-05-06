import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8006';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const queryAPI = async (query) => {
  try {
    // Generate or retrieve user session info
    const userId = localStorage.getItem('user_id') || 'anonymous';
    const sessionId = localStorage.getItem('session_id') || `session_${new Date().getTime()}`;
    
    // Store session info for future use
    if (!localStorage.getItem('user_id')) {
      localStorage.setItem('user_id', userId);
    }
    if (!localStorage.getItem('session_id')) {
      localStorage.setItem('session_id', sessionId);
    }
    
    const response = await api.post('/query', { 
      query, 
      user_id: userId, 
      session_id: sessionId 
    });
    return response.data;
  } catch (error) {
    console.error('Query API error:', error);
    throw error;
  }
};

export const uploadBill = async (file) => {
  try {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await api.post('/bill', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  } catch (error) {
    console.error('Bill upload error:', error);
    throw error;
  }
};

export const getInventory = async () => {
  try {
    const response = await api.get('/inventory');
    return response.data;
  } catch (error) {
    if (error.response?.status === 404) {
      try {
        const fallbackResponse = await queryAPI('what do i have in inventory');
        return {
          items: fallbackResponse.inventory_data?.available || [],
          source: 'query-fallback',
        };
      } catch (fallbackError) {
        console.error('Inventory fallback fetch error:', fallbackError);
        throw fallbackError;
      }
    }
    console.error('Inventory fetch error:', error);
    throw error;
  }
};

export const addInventoryItem = async (payload) => {
  try {
    const response = await api.post('/inventory', payload);
    return response.data;
  } catch (error) {
    console.error('Inventory create error:', error);
    throw error;
  }
};

export const updateInventoryItem = async (payload) => {
  try {
    const response = await api.put('/inventory', payload);
    return response.data;
  } catch (error) {
    if (error.response?.status === 404) {
      throw new Error('Inventory save is unavailable because the backend needs to be restarted to load the new /inventory route.');
    }

    console.error('Inventory update error:', error);
    throw error;
  }
};

export const deleteInventoryItem = async (name) => {
  try {
    const response = await api.delete('/inventory', {
      data: { name },
    });
    return response.data;
  } catch (error) {
    if (error.response?.status === 404) {
      throw new Error('Inventory delete is unavailable because the backend needs to be restarted to load the new /inventory route.');
    }

    console.error('Inventory delete error:', error);
    throw error;
  }
};

export const getExpiringItems = async () => {
  try {
    const response = await api.get('/inventory/expiring');
    return response.data;
  } catch (error) {
    console.error('Expiring items error:', error);
    throw error;
  }
};

export const logNutritionEntry = async (payload) => {
  try {
    const response = await api.post('/nutrition', payload);
    return response.data;
  } catch (error) {
    console.error('Nutrition log error:', error);
    throw error;
  }
};

export const getNutritionHistory = async (days = 7) => {
  try {
    const response = await api.get(`/nutrition?days=${days}`);
    return response.data;
  } catch (error) {
    console.error('Nutrition fetch error:', error);
    throw error;
  }
};

export const getModelAccuracy = async () => {
  try {
    const response = await api.get('/model-accuracy');
    return response;
  } catch (error) {
    console.error('Model accuracy fetch error:', error);
    throw error;
  }
};

export const getConversationHistory = async (userId = 'anonymous', limit = 10, days = 30) => {
  try {
    const response = await api.get(`/conversation-history?user_id=${userId}&limit=${limit}&days=${days}`);
    return response;
  } catch (error) {
    console.error('Conversation history fetch error:', error);
    throw error;
  }
};

export const getUserProfile = async (userId = 'anonymous') => {
  try {
    const response = await api.get(`/user-profile?user_id=${userId}`);
    return response;
  } catch (error) {
    console.error('User profile fetch error:', error);
    throw error;
  }
};

export const healthCheck = async () => {
  try {
    const response = await api.get('/health');
    return response.data;
  } catch (error) {
    console.error('Health check error:', error);
    throw error;
  }
};

export default api;
