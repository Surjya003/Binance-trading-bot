"""
Test file to verify that fixtures are working correctly.
"""

def test_app_fixture(app):
    """Test that the app fixture works."""
    assert app is not None


def test_selenium_fixture(selenium_driver):
    """Test that the selenium driver fixture works."""
    assert selenium_driver is not None