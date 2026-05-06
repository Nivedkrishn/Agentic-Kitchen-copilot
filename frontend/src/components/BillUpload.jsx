import { useState } from 'react';
import { Upload, Image as ImageIcon, CheckCircle2, XCircle, Loader2, Receipt, Sparkles } from 'lucide-react';
import { uploadBill } from '../services/api';

const BillUpload = () => {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      if (selectedFile.type.startsWith('image/')) {
        setFile(selectedFile);
        setError(null);
        setResult(null);
        
        // Create preview
        const reader = new FileReader();
        reader.onloadend = () => {
          setPreview(reader.result);
        };
        reader.readAsDataURL(selectedFile);
      } else {
        setError('Please select an image file');
        setFile(null);
        setPreview(null);
      }
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await uploadBill(file);
      setResult(response);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Failed to upload bill');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setFile(null);
    setPreview(null);
    setResult(null);
    setError(null);
  };

  return (
    <div className="max-w-4xl mx-auto fade-in">
      <div className="glass-effect-strong rounded-3xl shadow-2xl p-8 border-2 border-orange-100">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-br from-orange-500 to-amber-500 rounded-2xl shadow-xl mb-4">
            <Receipt className="w-10 h-10 text-white" />
          </div>
          <h2 className="text-4xl font-bold gradient-text mb-3 flex items-center justify-center space-x-2">
            <span>Upload Grocery Bill</span>
            <Sparkles className="w-6 h-6 text-amber-500" />
          </h2>
          <p className="text-gray-600 text-lg">
            Upload an image of your grocery receipt to automatically update your inventory
          </p>
        </div>

        {/* Upload Area */}
        {!file && (
          <div className="border-3 border-dashed border-orange-300 rounded-2xl p-16 text-center hover:border-orange-400 transition-all duration-300 bg-gradient-to-br from-orange-50 to-amber-50 hover:shadow-lg">
            <input
              type="file"
              accept="image/*"
              onChange={handleFileChange}
              className="hidden"
              id="file-upload"
            />
            <label
              htmlFor="file-upload"
              className="cursor-pointer flex flex-col items-center space-y-6"
            >
              <div className="bg-gradient-to-br from-orange-500 to-amber-500 p-6 rounded-full shadow-xl transform hover:scale-110 transition-transform">
                <Upload className="w-12 h-12 text-white" />
              </div>
              <div>
                <p className="text-xl font-bold text-gray-700 mb-2">
                  Click to upload or drag and drop
                </p>
                <p className="text-sm text-gray-500">
                  PNG, JPG, JPEG up to 10MB
                </p>
              </div>
            </label>
          </div>
        )}

        {/* Preview Area */}
        {preview && (
          <div className="mb-6 fade-in">
            <div className="relative bg-gradient-to-br from-gray-50 to-gray-100 rounded-2xl p-6 shadow-xl border-2 border-gray-200">
              <img
                src={preview}
                alt="Bill preview"
                className="max-w-full h-auto rounded-xl mx-auto max-h-96 object-contain shadow-lg"
              />
              <button
                onClick={handleReset}
                className="absolute top-8 right-8 bg-red-500 text-white p-3 rounded-full hover:bg-red-600 transition-all duration-200 shadow-lg hover:scale-110"
              >
                <XCircle className="w-6 h-6" />
              </button>
            </div>
            <div className="mt-6 flex justify-center space-x-4">
              <button
                onClick={handleUpload}
                disabled={loading}
                className="px-8 py-4 gradient-bg gradient-bg-hover text-white rounded-xl disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 shadow-xl hover:shadow-2xl flex items-center space-x-3 font-semibold text-lg transform hover:scale-105"
              >
                {loading ? (
                  <>
                    <Loader2 className="w-6 h-6 animate-spin" />
                    <span>Processing...</span>
                  </>
                ) : (
                  <>
                    <ImageIcon className="w-6 h-6" />
                    <span>Process Bill</span>
                  </>
                )}
              </button>
              <button
                onClick={handleReset}
                disabled={loading}
                className="px-8 py-4 bg-gray-200 text-gray-700 rounded-xl hover:bg-gray-300 transition-all duration-200 font-semibold text-lg shadow-lg hover:shadow-xl"
              >
                Cancel
              </button>
            </div>
          </div>
        )}

        {/* Error Display */}
        {error && (
          <div className="mb-6 fade-in bg-red-50 border-2 border-red-300 rounded-xl p-5 shadow-lg">
            <div className="flex items-center space-x-3">
              <XCircle className="w-6 h-6 text-red-600 flex-shrink-0" />
              <p className="text-red-800 font-medium">{error}</p>
            </div>
          </div>
        )}

        {/* Result Display */}
        {result && (
          <div className="fade-in bg-gradient-to-br from-green-50 to-emerald-50 border-2 border-green-300 rounded-2xl p-8 shadow-xl">
            <div className="flex items-center space-x-4 mb-6">
              <div className="bg-gradient-to-br from-green-500 to-emerald-500 p-3 rounded-xl shadow-lg">
                <CheckCircle2 className="w-8 h-8 text-white" />
              </div>
              <div>
                <h3 className="text-2xl font-bold text-green-800">Bill Processed Successfully!</h3>
                <p className="text-green-600">Your inventory has been updated</p>
              </div>
            </div>
            
            {/* Accuracy Display */}
            {result.accuracy && (
              <div className="bg-white rounded-xl p-6 border border-blue-200 shadow-sm mb-4">
                <h4 className="font-bold text-blue-800 mb-4 text-lg flex items-center space-x-2">
                  <span>📊</span>
                  <span>Extraction Accuracy</span>
                </h4>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  {result.accuracy.ocr_confidence && (
                    <div className="text-center">
                      <div className="text-2xl font-bold text-blue-600">
                        {result.accuracy.ocr_confidence.toFixed(1)}%
                      </div>
                      <div className="text-sm text-gray-600">OCR Confidence</div>
                    </div>
                  )}
                  {result.accuracy.items_extracted !== undefined && (
                    <div className="text-center">
                      <div className="text-2xl font-bold text-green-600">
                        {result.accuracy.items_extracted}
                      </div>
                      <div className="text-sm text-gray-600">Items Found</div>
                    </div>
                  )}
                  {result.accuracy.text_length && (
                    <div className="text-center">
                      <div className="text-2xl font-bold text-purple-600">
                        {result.accuracy.text_length}
                      </div>
                      <div className="text-sm text-gray-600">Text Characters</div>
                    </div>
                  )}
                  {result.accuracy.processing_method && (
                    <div className="text-center">
                      <div className="text-lg font-bold text-orange-600 capitalize">
                        {result.accuracy.processing_method.replace('_', ' ')}
                      </div>
                      <div className="text-sm text-gray-600">Method</div>
                    </div>
                  )}
                </div>
                {result.accuracy.error && (
                  <div className="mt-3 p-3 bg-red-50 border border-red-200 rounded-lg">
                    <p className="text-red-700 text-sm">⚠️ {result.accuracy.error}</p>
                  </div>
                )}
              </div>
            )}

            {result.logs && result.logs.length > 0 ? (
              <div className="bg-white rounded-xl p-6 border border-green-200 shadow-sm">
                <h4 className="font-bold text-green-800 mb-4 text-lg flex items-center space-x-2">
                  <span>✅</span>
                  <span>Items Added/Updated:</span>
                </h4>
                <div className="space-y-2 max-h-64 overflow-y-auto">
                  {result.logs.map((log, idx) => (
                    <div key={idx} className="text-green-700 text-sm bg-green-50 p-3 rounded-lg border border-green-100 flex items-start space-x-2">
                      <div className="w-2 h-2 bg-green-500 rounded-full mt-2 flex-shrink-0"></div>
                      <span className="font-medium">{log}</span>
                    </div>
                  ))}
                </div>
                {result.message && (
                  <p className="text-green-600 text-sm mt-3 bg-green-50 p-2 rounded border border-green-100">
                    {result.message}
                  </p>
                )}
              </div>
            ) : (
              <p className="text-green-700 bg-white p-4 rounded-lg border border-green-200">No items were found in the bill.</p>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default BillUpload;
