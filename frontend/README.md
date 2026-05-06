# Agentic Kitchen Copilot Frontend

Modern React frontend for the Agentic Kitchen Copilot AI Kitchen Assistant.

## Features

- 🍽️ **Chat Interface** - Interactive chat with the AI kitchen assistant
- 📄 **Bill Upload** - Upload grocery bills to automatically update inventory
- ⏰ **Expiring Items** - View items that are expired or expiring soon
- 🎨 **Modern UI** - Beautiful, responsive design with Tailwind CSS
- 📱 **Responsive** - Works on desktop, tablet, and mobile devices

## Tech Stack

- **React 18** - UI library
- **Vite** - Build tool and dev server
- **Tailwind CSS** - Styling
- **Axios** - HTTP client
- **Lucide React** - Icons

## Getting Started

### Prerequisites

- Node.js 18+ and npm/yarn/pnpm
- Backend server running on `http://localhost:8004`

### Installation

```bash
# Install dependencies
npm install

# Create environment file
cp .env.example .env

# Edit .env if your backend is on a different URL
# VITE_API_URL=http://localhost:8004
```

### Development

```bash
# Start development server
npm run dev
```

The app will be available at `http://localhost:3000`

### Build

```bash
# Build for production
npm run build

# Preview production build
npm run preview
```

## Project Structure

```
frontend/
├── src/
│   ├── components/       # React components
│   │   ├── ChatInterface.jsx
│   │   ├── BillUpload.jsx
│   │   ├── ExpiringItems.jsx
│   │   ├── RecipeCard.jsx
│   │   ├── ShoppingCard.jsx
│   │   ├── HealthCard.jsx
│   │   └── InventoryCard.jsx
│   ├── services/        # API services
│   │   └── api.js
│   ├── App.jsx          # Main app component
│   ├── main.jsx         # Entry point
│   └── index.css        # Global styles
├── index.html
├── package.json
├── vite.config.js
└── tailwind.config.js
```

## API Integration

The frontend communicates with the backend API at `http://localhost:8004`:

- `POST /query` - Send chat queries
- `POST /bill` - Upload grocery bill images
- `GET /inventory/expiring` - Get expiring items
- `GET /health` - Health check

## Environment Variables

- `VITE_API_URL` - Backend API URL (default: `http://localhost:8004`)

## License

Part of the Agentic Kitchen Copilot project.
