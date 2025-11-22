import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch
from src.main import app

client = TestClient(app)

# Mock the Binance Client
@pytest.fixture
def mock_binance_client():
    with patch('src.utils.binance_client.get_binance_client') as mock_get_client:
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        yield mock_client

def test_stop_limit_order(mock_binance_client):
    # Mock account check
    mock_binance_client.get_account.return_value = {}
    
    # Mock successful order response
    mock_binance_client.futures_create_order.return_value = {
        'orderId': 12345,
        'symbol': 'BTCUSDT',
        'status': 'NEW',
        'type': 'STOP',
        'side': 'BUY'
    }

    response = client.post("/api/stop-limit/place", json={
        "symbol": "BTCUSDT",
        "side": "BUY",
        "quantity": 0.001,
        "stop_price": 50000.0,
        "limit_price": 50100.0
    })

    # Debug output if failed
    if response.status_code != 200:
        print(response.json())

    assert response.status_code == 200
    assert response.json()['status'] == 'success'
    assert response.json()['data']['orderId'] == 12345

def test_oco_order(mock_binance_client):
    # Mock batch orders for OCO
    mock_binance_client.futures_batch_orders.return_value = [
        {'orderId': 111, 'type': 'LIMIT'},
        {'orderId': 222, 'type': 'STOP'}
    ]

    response = client.post("/api/oco/place", json={
        "symbol": "BTCUSDT",
        "side": "BUY",
        "quantity": 0.001,
        "limit_price": 45000.0,
        "stop_price": 55000.0,
        "stop_limit_price": 55100.0
    })

    if response.status_code != 200:
        print(response.json())

    assert response.status_code == 200
    assert response.json()['status'] == 'success'

def test_twap_start(mock_binance_client):
    response = client.post("/api/twap/start", json={
        "symbol": "BTCUSDT",
        "side": "BUY",
        "total_quantity": 1.0,
        "num_orders": 10,
        "duration_minutes": 60
    })

    assert response.status_code == 200
    assert response.json()['success'] == True
    assert 'execution_id' in response.json()['data']

def test_twap_history():
    response = client.get("/api/twap/history")
    assert response.status_code == 200
    assert 'executions' in response.json()['data']

def test_grid_setup(mock_binance_client):
    # Mock current price
    mock_binance_client.futures_symbol_ticker.return_value = {'price': '45000.00'}
    
    # Mock batch order creation
    mock_binance_client.futures_batch_orders.return_value = [
        {'orderId': 1}, {'orderId': 2}, {'orderId': 3}, {'orderId': 4}, {'orderId': 5}
    ]

    response = client.post("/api/strategies/grid/setup", json={
        "symbol": "BTCUSDT",
        "lower_price": 40000.0,
        "upper_price": 50000.0,
        "grid_levels": 5,
        "quantity_per_order": 0.001
    })

    if response.status_code != 200:
        print(response.json())

    assert response.status_code == 200
    assert response.json()['message'] == "Grid orders set up"

    assert response.status_code == 200
    assert response.json()['status'] == 'success'
    assert response.json()['data']['orders_placed'] == 5
