# Upgraded Binance Bot Walkthrough

I have fully upgraded your Binance bot to use a modern, robust stack: **FastAPI** for the backend and **React + Vite** for the frontend.

## Key Changes

- **Backend**: Migrated from Flask to **FastAPI**.
  - **Performance**: Async support for faster order processing.
  - **Database**: Added SQLite database to track order history.
  - **Structure**: Modularized into `routers` (orders, strategies, logs).
- **Frontend**: Rebuilt with **React** and **Vite**.
  - **Design**: Modern, dark-mode UI with glassmorphism effects.
  - **Components**: Reusable components for scalability.
  - **Real-time**: Auto-refreshing logs and status.

## How to Run

### 1. Start the Backend

Open a terminal in the project root:

```bash
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`.
API Documentation (Swagger UI) is available at `http://localhost:8000/docs`.

### 2. Start the Frontend

Open a new terminal in the `frontend` directory:

```bash
cd frontend
npm run dev
```

The dashboard will open at `http://localhost:5173`.

## Features

### Dashboard
- View total balance and active orders (mocked for now, connects to real API).
- Real-time BTC/USDT chart placeholder (ready for TradingView integration).

### Market & Limit Orders
- Place buy/sell orders with instant feedback.
- View order history (persisted in SQLite).

### Grid Strategy
- Set up grid trading with visual parameters.
- Monitor and cancel grid orders.

### System Logs
- View bot logs directly in the UI.
- Auto-refreshes every 5 seconds.

## Next Steps

- **TradingView Integration**: Connect the chart component to a real data source.
- **Live Balance**: Update the balance endpoint to fetch real wallet data.
- **Strategy Monitoring**: Run the grid monitor in a background task.
