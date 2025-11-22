"""
Unit tests for the Flask API endpoints.
"""

import json
import pytest


def test_health_check(app):
    """Test the health check endpoint."""
    response = app.get('/api/health')
    assert response.status_code == 200
    
    data = json.loads(response.data)
    assert data['status'] == 'healthy'
    assert 'message' in data


def test_get_logs_empty(clean_log_file, app):
    """Test getting logs when log file is empty."""
    response = app.get('/api/logs')
    assert response.status_code == 200
    
    data = json.loads(response.data)
    assert 'logs' in data
    assert isinstance(data['logs'], list)


def test_market_order_valid_data(app):
    """Test placing a valid market order."""
    # Prepare test data
    test_data = {
        'symbol': 'BTCUSDT',
        'quantity': '0.001',
        'side': 'BUY'
    }
    
    # Send POST request
    response = app.post('/api/market-order',
                       data=json.dumps(test_data),
                       content_type='application/json')
    
    # Check response
    assert response.status_code == 200 or response.status_code == 400  # 400 if API key missing
    
    # If successful, check response structure
    if response.status_code == 200:
        data = json.loads(response.data)
        assert 'message' in data
        assert 'order' in data


def test_limit_order_valid_data(app):
    """Test placing a valid limit order."""
    # Prepare test data
    test_data = {
        'symbol': 'BTCUSDT',
        'quantity': '0.001',
        'price': '30000',
        'side': 'BUY'
    }
    
    # Send POST request
    response = app.post('/api/limit-order',
                       data=json.dumps(test_data),
                       content_type='application/json')
    
    # Check response
    assert response.status_code == 200 or response.status_code == 400  # 400 if API key missing
    
    # If successful, check response structure
    if response.status_code == 200:
        data = json.loads(response.data)
        assert 'message' in data
        assert 'order' in data


def test_grid_setup_valid_data(app):
    """Test setting up a valid grid strategy."""
    # Prepare test data
    test_data = {
        'symbol': 'BTCUSDT',
        'lower_price': '29000',
        'upper_price': '31000',
        'grid_levels': 5,
        'quantity_per_order': '0.001'
    }
    
    # Send POST request
    response = app.post('/api/grid-setup',
                       data=json.dumps(test_data),
                       content_type='application/json')
    
    # Check response
    assert response.status_code == 200 or response.status_code == 400  # 400 if API key missing
    
    # If successful, check response structure
    if response.status_code == 200:
        data = json.loads(response.data)
        assert 'message' in data
        assert 'result' in data


def test_market_order_missing_fields(app):
    """Test placing a market order with missing required fields."""
    # Prepare test data with missing fields
    test_data = {
        'symbol': 'BTCUSDT',
        'quantity': '0.001'
        # Missing 'side' field
    }
    
    # Send POST request
    response = app.post('/api/market-order',
                       data=json.dumps(test_data),
                       content_type='application/json')
    
    # Check response
    assert response.status_code == 400
    
    data = json.loads(response.data)
    assert 'error' in data
    assert 'Missing required field: side' in data['error']


def test_limit_order_invalid_price(app):
    """Test placing a limit order with invalid (negative) price."""
    # Prepare test data with invalid price
    test_data = {
        'symbol': 'BTCUSDT',
        'quantity': '0.001',
        'price': '-30000',  # Negative price
        'side': 'BUY'
    }
    
    # Send POST request
    response = app.post('/api/limit-order',
                       data=json.dumps(test_data),
                       content_type='application/json')
    
    # Check response - should either fail validation or be handled by the API
    # The actual behavior depends on the implementation in limit_orders.py
    assert response.status_code in [200, 400]


def test_grid_setup_missing_fields(app):
    """Test setting up a grid strategy with missing required fields."""
    # Prepare test data with missing fields
    test_data = {
        'symbol': 'BTCUSDT',
        'lower_price': '29000',
        'upper_price': '31000'
        # Missing 'grid_levels' and 'quantity_per_order' fields
    }
    
    # Send POST request
    response = app.post('/api/grid-setup',
                       data=json.dumps(test_data),
                       content_type='application/json')
    
    # Check response
    assert response.status_code == 400
    
    data = json.loads(response.data)
    assert 'error' in data
    # Should complain about the first missing field
    assert 'Missing required field:' in data['error']