import { useEffect, useMemo, useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  Loader2,
  Package,
  Pencil,
  Plus,
  RefreshCw,
  Save,
  Sparkles,
  Trash2,
  XCircle,
} from 'lucide-react';
import { addInventoryItem, deleteInventoryItem, getInventory, updateInventoryItem } from '../services/api';

const formatDateInputValue = (value) => {
  if (!value) {
    return '';
  }

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return '';
  }

  return date.toISOString().split('T')[0];
};

const createDraftFromItem = (item) => ({
  original_name: item.name || '',
  name: item.name || '',
  quantity: item.quantity || '',
  expiry_date: formatDateInputValue(item.expiry_date),
});

const createEmptyDraft = () => ({
  original_name: '',
  name: '',
  quantity: '',
  expiry_date: '',
});

const getInventoryActionErrorMessage = (error, fallbackMessage) => {
  return error.response?.data?.detail || error.message || fallbackMessage;
};

const InventoryManagement = () => {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [creating, setCreating] = useState(false);
  const [deletingItem, setDeletingItem] = useState('');
  const [editingItem, setEditingItem] = useState('');
  const [isAdding, setIsAdding] = useState(false);
  const [draft, setDraft] = useState(createEmptyDraft());
  const [newItemDraft, setNewItemDraft] = useState(createEmptyDraft());
  const [error, setError] = useState('');
  const [successMessage, setSuccessMessage] = useState('');

  const sortedItems = useMemo(() => {
    return [...items].sort((firstItem, secondItem) => {
      if ((firstItem.expired ? 1 : 0) !== (secondItem.expired ? 1 : 0)) {
        return firstItem.expired ? -1 : 1;
      }

      if ((firstItem.urgent ? 1 : 0) !== (secondItem.urgent ? 1 : 0)) {
        return firstItem.urgent ? -1 : 1;
      }

      return (firstItem.name || '').localeCompare(secondItem.name || '');
    });
  }, [items]);

  const fetchInventory = async ({ showLoader = true } = {}) => {
    if (showLoader) {
      setLoading(true);
    } else {
      setRefreshing(true);
    }

    setError('');

    try {
      const response = await getInventory();
      setItems(response.items || []);
    } catch (err) {
      setError(getInventoryActionErrorMessage(err, 'Failed to load inventory.'));
    } finally {
      if (showLoader) {
        setLoading(false);
      } else {
        setRefreshing(false);
      }
    }
  };

  useEffect(() => {
    fetchInventory();
  }, []);

  const handleEdit = (item) => {
    setIsAdding(false);
    setNewItemDraft(createEmptyDraft());
    setEditingItem(item.name || '');
    setDraft(createDraftFromItem(item));
    setError('');
    setSuccessMessage('');
  };

  const handleStartAdd = () => {
    setEditingItem('');
    setDraft(createEmptyDraft());
    setIsAdding(true);
    setNewItemDraft(createEmptyDraft());
    setError('');
    setSuccessMessage('');
  };

  const handleCancel = () => {
    setEditingItem('');
    setDraft(createEmptyDraft());
  };

  const handleCancelAdd = () => {
    setIsAdding(false);
    setNewItemDraft(createEmptyDraft());
  };

  const handleSave = async () => {
    if (!draft.name.trim() || !draft.quantity.trim()) {
      setError('Item name and quantity are required.');
      return;
    }

    setSaving(true);
    setError('');
    setSuccessMessage('');

    try {
      const response = await updateInventoryItem({
        original_name: draft.original_name,
        name: draft.name.trim(),
        quantity: draft.quantity.trim(),
        expiry_date: draft.expiry_date || null,
      });

      setItems(response.items || []);
      setSuccessMessage(response.message || 'Inventory updated successfully.');
      setEditingItem('');
      setDraft(createEmptyDraft());
    } catch (err) {
      setError(getInventoryActionErrorMessage(err, 'Failed to update inventory item.'));
    } finally {
      setSaving(false);
    }
  };

  const handleAddItem = async () => {
    if (!newItemDraft.name.trim() || !newItemDraft.quantity.trim()) {
      setError('Item name and quantity are required to add an inventory item.');
      return;
    }

    setCreating(true);
    setError('');
    setSuccessMessage('');

    try {
      const response = await addInventoryItem({
        name: newItemDraft.name.trim(),
        quantity: newItemDraft.quantity.trim(),
        expiry_date: newItemDraft.expiry_date || null,
      });

      setItems(response.items || []);
      setSuccessMessage(response.message || 'Inventory item added successfully.');
      setIsAdding(false);
      setNewItemDraft(createEmptyDraft());
    } catch (err) {
      setError(getInventoryActionErrorMessage(err, 'Failed to add inventory item.'));
    } finally {
      setCreating(false);
    }
  };

  const handleDelete = async (itemName) => {
    const confirmed = window.confirm(`Delete ${itemName} from inventory?`);

    if (!confirmed) {
      return;
    }

    setDeletingItem(itemName);
    setError('');
    setSuccessMessage('');

    try {
      const response = await deleteInventoryItem(itemName);
      setItems(response.items || []);
      setSuccessMessage(response.message || 'Inventory item deleted successfully.');

      if (editingItem === itemName) {
        handleCancel();
      }
    } catch (err) {
      setError(getInventoryActionErrorMessage(err, 'Failed to delete inventory item.'));
    } finally {
      setDeletingItem('');
    }
  };

  const getStatusLabel = (item) => {
    if (item.expired) {
      return 'Expired';
    }

    if (item.urgent) {
      return 'Expiring soon';
    }

    return 'Fresh';
  };

  const getStatusClasses = (item) => {
    if (item.expired) {
      return 'bg-red-100 text-red-700 border-red-200';
    }

    if (item.urgent) {
      return 'bg-yellow-100 text-yellow-700 border-yellow-200';
    }

    return 'bg-green-100 text-green-700 border-green-200';
  };

  return (
    <div className="max-w-6xl mx-auto fade-in">
      <div className="glass-effect-strong rounded-3xl shadow-2xl p-8 border-2 border-orange-100">
        <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between mb-8">
          <div>
            <div className="flex items-center space-x-3 mb-2">
              <div className="bg-gradient-to-br from-blue-500 to-cyan-500 p-2 rounded-xl shadow-lg">
                <Package className="w-6 h-6 text-white" />
              </div>
              <h2 className="text-4xl font-bold gradient-text flex items-center space-x-2">
                <span>Inventory Management</span>
                <Sparkles className="w-6 h-6 text-amber-500" />
              </h2>
            </div>
            <p className="text-gray-600 text-lg ml-14">
              Edit inventory items here and save them directly to the backend database.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <button
              onClick={handleStartAdd}
              disabled={loading || saving || creating}
              className="px-6 py-3 bg-blue-600 text-white rounded-xl hover:bg-blue-700 disabled:opacity-50 transition-all duration-200 flex items-center space-x-2 font-semibold shadow-lg transform hover:scale-105"
            >
              <Plus className="w-5 h-5" />
              <span>Add Item</span>
            </button>
            <button
              onClick={() => fetchInventory({ showLoader: false })}
              disabled={refreshing || loading || saving || creating}
              className="px-6 py-3 gradient-bg gradient-bg-hover text-white rounded-xl hover:shadow-xl disabled:opacity-50 transition-all duration-200 flex items-center space-x-2 font-semibold shadow-lg transform hover:scale-105"
            >
              {refreshing ? (
                <Loader2 className="w-5 h-5 animate-spin" />
              ) : (
                <RefreshCw className="w-5 h-5" />
              )}
              <span>Refresh</span>
            </button>
          </div>
        </div>

        {isAdding && (
          <div className="bg-white rounded-2xl border-2 border-blue-100 shadow-lg p-6 mb-6 space-y-5">
            <div className="flex items-center justify-between gap-4">
              <div>
                <h3 className="text-2xl font-bold text-gray-800">Add Inventory Item</h3>
                <p className="text-gray-600 mt-1">Answer these questions to add a new item to your inventory.</p>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={handleAddItem}
                  disabled={creating || saving}
                  className="p-3 bg-green-50 text-green-600 rounded-xl hover:bg-green-100 transition-colors disabled:opacity-50"
                  type="button"
                >
                  {creating ? <Loader2 className="w-5 h-5 animate-spin" /> : <Save className="w-5 h-5" />}
                </button>
                <button
                  onClick={handleCancelAdd}
                  disabled={creating}
                  className="p-3 bg-red-50 text-red-600 rounded-xl hover:bg-red-100 transition-colors disabled:opacity-50"
                  type="button"
                >
                  <XCircle className="w-5 h-5" />
                </button>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-semibold text-gray-600 mb-2">What item do you want to add?</label>
                <input
                  type="text"
                  value={newItemDraft.name}
                  onChange={(event) => setNewItemDraft((currentDraft) => ({ ...currentDraft, name: event.target.value }))}
                  className="w-full px-3 py-2 rounded-lg border-2 border-blue-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  disabled={creating}
                  placeholder="e.g. milk"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-600 mb-2">How much quantity do you have?</label>
                <input
                  type="text"
                  value={newItemDraft.quantity}
                  onChange={(event) => setNewItemDraft((currentDraft) => ({ ...currentDraft, quantity: event.target.value }))}
                  className="w-full px-3 py-2 rounded-lg border-2 border-blue-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  disabled={creating}
                  placeholder="e.g. 2 litres"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-600 mb-2">When does it expire? (optional)</label>
                <input
                  type="date"
                  value={newItemDraft.expiry_date}
                  onChange={(event) => setNewItemDraft((currentDraft) => ({ ...currentDraft, expiry_date: event.target.value }))}
                  className="w-full px-3 py-2 rounded-lg border-2 border-blue-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  disabled={creating}
                />
              </div>
            </div>
          </div>
        )}

        {error && (
          <div className="bg-red-50 border-2 border-red-300 rounded-xl p-4 mb-6 shadow-lg">
            <div className="flex items-center space-x-3">
              <AlertTriangle className="w-5 h-5 text-red-600 flex-shrink-0" />
              <p className="text-red-800 font-medium">{error}</p>
            </div>
          </div>
        )}

        {successMessage && (
          <div className="bg-green-50 border-2 border-green-300 rounded-xl p-4 mb-6 shadow-lg">
            <div className="flex items-center space-x-3">
              <CheckCircle2 className="w-5 h-5 text-green-600 flex-shrink-0" />
              <p className="text-green-800 font-medium">{successMessage}</p>
            </div>
          </div>
        )}

        {loading ? (
          <div className="text-center py-16">
            <Loader2 className="w-16 h-16 animate-spin text-orange-500 mx-auto mb-4" />
            <p className="text-gray-600 text-lg font-medium">Loading inventory...</p>
          </div>
        ) : sortedItems.length === 0 ? (
          <div className="bg-gradient-to-br from-yellow-50 to-orange-50 border-2 border-yellow-300 rounded-2xl p-8 text-center shadow-lg">
            <Package className="w-16 h-16 text-yellow-500 mx-auto mb-3" />
            <p className="text-yellow-800 font-bold text-xl">No inventory items found.</p>
            <p className="text-yellow-700 mt-2">Add items here, through chat, or via bill upload.</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            {sortedItems.map((item) => {
              const isEditing = editingItem === item.name;

              return (
                <div
                  key={item.name}
                  className="bg-white rounded-2xl border-2 border-orange-100 shadow-lg p-5 space-y-4"
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1 min-w-0">
                      {isEditing ? (
                        <input
                          type="text"
                          value={draft.name}
                          onChange={(event) => setDraft((currentDraft) => ({ ...currentDraft, name: event.target.value }))}
                          className="w-full px-3 py-2 rounded-lg border-2 border-blue-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                          disabled={saving}
                        />
                      ) : (
                        <h3 className="text-xl font-bold text-gray-800 capitalize break-words">{item.name}</h3>
                      )}

                      <div className="mt-3 flex flex-wrap items-center gap-2">
                        <span className={`px-3 py-1 rounded-full border text-sm font-semibold ${getStatusClasses(item)}`}>
                          {getStatusLabel(item)}
                        </span>
                        {typeof item.days_remaining === 'number' && (
                          <span className="text-sm text-gray-600 font-medium">
                            {item.days_remaining < 0
                              ? `Expired ${Math.abs(item.days_remaining)} day${Math.abs(item.days_remaining) !== 1 ? 's' : ''} ago`
                              : item.days_remaining === 0
                              ? 'Expires today'
                              : `${item.days_remaining} day${item.days_remaining !== 1 ? 's' : ''} remaining`}
                          </span>
                        )}
                      </div>
                    </div>

                    {!isEditing ? (
                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => handleEdit(item)}
                          className="p-3 bg-blue-50 text-blue-600 rounded-xl hover:bg-blue-100 transition-colors"
                          type="button"
                        >
                          <Pencil className="w-5 h-5" />
                        </button>
                        <button
                          onClick={() => handleDelete(item.name)}
                          disabled={deletingItem === item.name || saving}
                          className="p-3 bg-red-50 text-red-600 rounded-xl hover:bg-red-100 transition-colors disabled:opacity-50"
                          type="button"
                        >
                          {deletingItem === item.name ? <Loader2 className="w-5 h-5 animate-spin" /> : <Trash2 className="w-5 h-5" />}
                        </button>
                      </div>
                    ) : (
                      <div className="flex items-center gap-2">
                        <button
                          onClick={handleSave}
                          disabled={saving || deletingItem === item.name}
                          className="p-3 bg-green-50 text-green-600 rounded-xl hover:bg-green-100 transition-colors disabled:opacity-50"
                          type="button"
                        >
                          {saving ? <Loader2 className="w-5 h-5 animate-spin" /> : <Save className="w-5 h-5" />}
                        </button>
                        <button
                          onClick={handleCancel}
                          disabled={saving || deletingItem === item.name}
                          className="p-3 bg-red-50 text-red-600 rounded-xl hover:bg-red-100 transition-colors disabled:opacity-50"
                          type="button"
                        >
                          <XCircle className="w-5 h-5" />
                        </button>
                      </div>
                    )}
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-semibold text-gray-600 mb-2">Quantity</label>
                      {isEditing ? (
                        <input
                          type="text"
                          value={draft.quantity}
                          onChange={(event) => setDraft((currentDraft) => ({ ...currentDraft, quantity: event.target.value }))}
                          className="w-full px-3 py-2 rounded-lg border-2 border-blue-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                          disabled={saving}
                        />
                      ) : (
                        <div className="bg-orange-50 border border-orange-100 rounded-xl px-4 py-3 font-semibold text-gray-800">
                          {item.quantity}
                        </div>
                      )}
                    </div>

                    <div>
                      <label className="block text-sm font-semibold text-gray-600 mb-2">Expiry</label>
                      {isEditing ? (
                        <input
                          type="date"
                          value={draft.expiry_date}
                          onChange={(event) => setDraft((currentDraft) => ({ ...currentDraft, expiry_date: event.target.value }))}
                          className="w-full px-3 py-2 rounded-lg border-2 border-blue-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                          disabled={saving}
                        />
                      ) : (
                        <div className="bg-gray-50 border border-gray-200 rounded-xl px-4 py-3 text-gray-700 font-medium break-words">
                          {item.expiry_date ? new Date(item.expiry_date).toLocaleDateString() : 'Not available'}
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};

export default InventoryManagement;
