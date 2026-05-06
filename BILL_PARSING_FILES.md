# 📊 Bill Parsing Functionality - Linked Files

## 🎯 Core Files Structure

### **🔥 Main Bill Processing Files:**

#### 1. `backend/app.py`
- **Purpose**: Main FastAPI application with bill upload endpoint
- **Key Function**: `/bill` POST endpoint (lines ~400-450)
- **Role**: Handles file uploads, calls bill reader, updates inventory
- **Dependencies**: `bill_reader.parse_bill()`, MongoDB connection

#### 2. `backend/agents/inventory_service/bill_reader.py`
- **Purpose**: Core bill parsing logic with Azure Vision API
- **Key Functions**: 
  - `parse_bill()` - Main entry point (lines 199-288)
  - `fallback_text_parse_with_confidence()` - Text parsing (lines 293-339)
- **Role**: Extract text from images, identify grocery items, calculate confidence
- **Dependencies**: Azure OpenAI client, MongoDB, PIL, re, base64

#### 3. `backend/agents/inventory_service/inventory_db.py`
- **Purpose**: Database operations for inventory management
- **Key Functions**:
  - `upsert_inventory()` - Add/update items in MongoDB
  - `check_expiry()` - Check expiration dates
- **Role**: Store extracted items in inventory_vectors collection
- **Dependencies**: MongoDB, SentenceTransformer, datetime

#### 4. `backend/config.py`
- **Purpose**: Configuration settings for Azure services
- **Key Settings**:
  - `AZURE_OPENAI_API_KEY`
  - `AZURE_OPENAI_ENDPOINT` 
  - `AZURE_OPENAI_API_VERSION`
  - `AZURE_OPENAI_DEPLOYMENT`
- **Role**: Provides credentials for Azure Vision API calls

### **🔗 File Dependencies Flow:**

```
Frontend Upload → /bill endpoint → bill_reader.py → inventory_db.py → MongoDB
```

### **📋 Data Flow:**

1. **Frontend**: User uploads bill image via React component
2. **API Endpoint**: `/bill` in `app.py` receives file
3. **Image Processing**: `bill_reader.py` converts image, calls Azure Vision
4. **Text Extraction**: Azure Vision API extracts text from image
5. **Item Parsing**: `fallback_text_parse_with_confidence()` identifies groceries
6. **Database Update**: `upsert_inventory()` stores items in MongoDB
7. **Response**: Returns success message with extracted items count

### **🧪 Key Integration Points:**

#### **Azure Vision Integration:**
- Uses `AzureOpenAI` client from `config.py`
- Multiple method fallbacks for API compatibility
- Base64 image encoding for API calls

#### **MongoDB Integration:**
- Connection string in `inventory_db.py`
- Collection: `inventory_vectors`
- Item structure with embeddings, quantities, expiry dates

#### **Error Handling:**
- Graceful fallbacks when Azure Vision fails
- Text parsing with confidence scoring
- Comprehensive logging for debugging

### **🔧 Configuration Files:**

#### **Environment Variables:**
- Azure OpenAI credentials
- MongoDB connection string
- Model paths for embeddings

#### **Frontend Integration:**
- `BillUpload.jsx` component handles file selection
- API calls to `/bill` endpoint
- Displays extraction results and inventory updates

### **📊 Recent Changes Made:**

1. **Azure Vision API**: Replaced Tesseract OCR with cloud-based Vision API
2. **Method Fallbacks**: Added multiple Azure API method attempts
3. **Error Handling**: Enhanced exception handling and logging
4. **Text Parsing**: Improved grocery item detection with confidence scoring
5. **Variable Scoping**: Fixed Python variable scope issues

---

**These files work together to provide complete bill processing functionality from image upload to inventory update!**
