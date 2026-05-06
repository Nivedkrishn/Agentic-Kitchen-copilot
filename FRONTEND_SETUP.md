# Frontend Setup Guide

## Quick Start

### 1. Backend Setup

Make sure your backend is running:

```bash
cd backend
python app.py
```

The backend should be running on `http://localhost:8006`

### 2. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Create environment file (optional, defaults to localhost:8004)
cp .env.example .env

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:3001`

## Features

### 🍽️ Chat Interface
- Natural language queries about recipes, inventory, shopping, and nutrition
- Real-time responses from the AI kitchen assistant
- Structured display of recipes, shopping recommendations, health data, and inventory status

### 📄 Bill Upload
- Drag and drop or click to upload grocery bill images
- Automatic OCR processing
- Inventory auto-update from parsed bills

### ⏰ Expiring Items
- View items that are expired or expiring within 2 days
- Color-coded alerts (red for expired, yellow for expiring soon)
- Refresh button to update the list

## API Integration

The frontend communicates with these backend endpoints:

- `POST /query` - Main chat query endpoint
- `POST /bill` - Upload grocery bill for OCR
- `GET /inventory/expiring` - Get expiring items
- `GET /health` - Backend health check

## Troubleshooting

### CORS Issues
If you see CORS errors, make sure:
1. Backend CORS middleware is configured (already added in `app.py`)
2. Frontend is accessing the correct backend URL in `.env`

### Backend Connection
- Check backend status indicator in the header (green dot = online)
- Verify backend is running on port 8004
- Check browser console for API errors

### Build Issues
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

## Production Build

```bash
npm run build
```

The built files will be in the `dist/` directory.
