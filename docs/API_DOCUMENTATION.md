# API Documentation

The Binance Bot provides a RESTful API built with FastAPI. This documentation details the available endpoints.

## Base URL

`http://localhost:8000`

## Authentication

The API uses the API keys configured in the `.env` file. No additional authentication is required for local usage.

## Endpoints

### 1. System & Health

- **GET /health**
  - Check if the API is running.
  - **Response**: `{"status": "healthy", "timestamp": "..."}`

- **GET /api/system/logs**
  - Retrieve the last 100 lines of the bot log.
  - **Response**: `{"logs": [...]}`

### 2. Market Orders

- **POST /orders/market**
  - Place a market order.
  - **Body**:
    ```json
    {
      "symbol": "BTCUSDT",
      "side": "BUY",
      "quantity": 0.001
    }
    ```

- **GET /orders/history**
  - Get order history.
  - **Query Params**: `limit` (default 50)

### 3. Limit Orders

- **POST /orders/limit**
  - Place a limit order.
  - **Body**:
    ```json
    {
      "symbol": "BTCUSDT",
      "side": "BUY",
      "quantity": 0.001,
      "price": 50000.0
    }
    ```

### 4. Stop-Limit Orders

- **POST /stop-limit/place**
  - Place a stop-limit order.
  - **Body**:
    ```json
    {
      "symbol": "BTCUSDT",
      "side": "BUY",
      "quantity": 0.001,
      "stop_price": 50000.0,
      "limit_price": 50100.0
    }
    ```

- **GET /stop-limit/active**
  - Get active stop-limit orders.

- **DELETE /stop-limit/cancel/{order_id}**
  - Cancel a stop-limit order.

### 5. OCO Orders

- **POST /oco/place**
  - Place an OCO order.
  - **Body**:
    ```json
    {
      "symbol": "BTCUSDT",
      "side": "BUY",
      "quantity": 0.001,
      "limit_price": 45000.0,
      "stop_price": 55000.0,
      "stop_limit_price": 55100.0
    }
    ```

- **GET /oco/active**
  - Get active OCO orders.

- **DELETE /oco/cancel/{order_list_id}**
  - Cancel an OCO order list.

### 6. TWAP Strategy

- **POST /twap/start**
  - Start a TWAP execution.
  - **Body**:
    ```json
    {
      "symbol": "BTCUSDT",
      "side": "BUY",
      "total_quantity": 1.0,
      "num_orders": 10,
      "duration_minutes": 60
    }
    ```

- **GET /twap/history**
  - Get TWAP execution history.

- **POST /twap/stop/{execution_id}**
  - Stop a running TWAP execution.

### 7. Grid Strategy

- **POST /strategies/grid/setup**
  - Start a grid strategy.
  - **Body**:
    ```json
    {
      "symbol": "BTCUSDT",
      "lower_price": 40000.0,
      "upper_price": 50000.0,
      "grid_levels": 5,
      "quantity_per_order": 0.001
    }
    ```

- **POST /strategies/grid/cancel**
  - Cancel all grid orders for a symbol.
  - **Body**: `{"symbol": "BTCUSDT"}`

## Error Handling

The API returns standard HTTP error codes:
- **400 Bad Request**: Invalid input parameters.
- **404 Not Found**: Resource not found.
- **500 Internal Server Error**: Server-side error or Binance API error.

Error responses typically include a detail message:
```json
{
  "detail": "Error message here"
}
```
