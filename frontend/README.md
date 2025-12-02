# Trading Dashboard Frontend

Vue.js frontend for the FastAPI Trading System.

## Features

- 📊 Interactive price charts with Chart.js
- 📈 Real-time strategy performance metrics
- 🎯 Adjustable MA periods
- 📋 Data table with recent records
- 🌙 Modern dark theme
- 📱 Responsive design

## Setup

```bash
# install dependencies
cd frontend
npm install

# run development server
npm run dev
```

The frontend will run on http://localhost:3000

## Build for Production

```bash
npm run build
```

## How It Works

The frontend connects to the FastAPI backend running on port 8000:
- Fetches OHLCV data from `/api/data`
- Gets strategy performance from `/api/strategy/performance`
- Displays interactive charts and metrics

## Tech Stack

- Vue 3 (Composition API)
- Vite (build tool)
- Chart.js (charts)
- Axios (HTTP client)
