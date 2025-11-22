# Automated Testing Suite

This directory contains the automated testing suite for the Binance Trading Bot.

## Directory Structure

```
tests/
├── __init__.py          # Package initializer
├── conftest.py          # Pytest configuration and fixtures
├── test_api.py          # Backend API unit tests
├── test_frontend.py     # Frontend E2E tests
└── requirements.txt     # Testing dependencies
```

## Test Organization

### Backend Unit Tests (`test_api.py`)
- Tests for all Flask API endpoints
- Validation of error handling with invalid data
- Health checks and log retrieval verification

### Frontend E2E Tests (`test_frontend.py`)
- End-to-end tests using Selenium WebDriver
- Testing user interactions with the dashboard
- Verification of DOM updates and UI behavior

## Running the Tests

### Prerequisites
1. Install Chrome/Chromium browser
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running All Tests
```bash
# From the project root directory
python -m pytest tests/ -v
```

### Running Specific Test Files
```bash
# Run only API tests
python -m pytest tests/test_api.py -v

# Run only frontend tests
python -m pytest tests/test_frontend.py -v
```

### Running Tests with Coverage
```bash
# Run tests with coverage report
python -m pytest tests/ --cov=api --cov=src --cov-report=html
```

## Test Fixtures

### `app` Fixture
Provides a Flask test client for API testing without starting a server.

### `flask_server` Fixture
Starts the Flask server in a background thread for E2E testing with Selenium.

### `clean_log_file` Fixture
Manages the log file state for tests that interact with logs.

### `selenium_driver` Fixture
Configures and provides a Chrome WebDriver instance for frontend testing.

## Integration Logic

The testing suite handles the complexity of running both backend and frontend tests:

1. **Backend Tests**: Use Flask's built-in test client to directly test API endpoints
2. **Frontend Tests**: Start the Flask server in a background thread and use Selenium to interact with the UI

This approach ensures that:
- Backend functionality can be tested in isolation
- Frontend interactions are tested against a real server
- Tests don't block each other
- Resources are properly cleaned up after tests

## Writing New Tests

1. Add new test functions to the appropriate test file
2. Use existing fixtures when possible
3. Follow the naming convention: `test_[descriptive_name]`
4. Include docstrings explaining what the test verifies
5. Handle exceptions appropriately and provide meaningful assertions