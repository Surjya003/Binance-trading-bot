#!/usr/bin/env python3
"""
Script to run the automated test suite.
"""

import subprocess
import sys
import os


def run_tests():
    """Run the test suite with pytest."""
    print("Running Binance Bot Test Suite")
    print("=" * 40)
    
    # Change to the project directory
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    
    # Run pytest with verbose output
    try:
        result = subprocess.run([
            sys.executable, "-m", "pytest", 
            "tests/", 
            "-v",
            "--tb=short"
        ], cwd=project_dir)
        
        if result.returncode == 0:
            print("\n✅ All tests passed!")
        else:
            print(f"\n❌ Tests failed with return code {result.returncode}")
            
        return result.returncode
        
    except FileNotFoundError:
        print("❌ Error: pytest not found. Please install it with: pip install pytest")
        return 1
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        return 1


def run_api_tests():
    """Run only the API tests."""
    print("Running API Tests")
    print("=" * 20)
    
    # Change to the project directory
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    
    # Run pytest with verbose output for API tests only
    try:
        result = subprocess.run([
            sys.executable, "-m", "pytest", 
            "tests/test_api.py", 
            "-v",
            "--tb=short"
        ], cwd=project_dir)
        
        return result.returncode
        
    except FileNotFoundError:
        print("❌ Error: pytest not found. Please install it with: pip install pytest")
        return 1
    except Exception as e:
        print(f"❌ Error running API tests: {e}")
        return 1


def run_frontend_tests():
    """Run only the frontend tests."""
    print("Running Frontend Tests")
    print("=" * 25)
    
    # Change to the project directory
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    
    # Run pytest with verbose output for frontend tests only
    try:
        result = subprocess.run([
            sys.executable, "-m", "pytest", 
            "tests/test_frontend.py", 
            "-v",
            "--tb=short"
        ], cwd=project_dir)
        
        return result.returncode
        
    except FileNotFoundError:
        print("❌ Error: pytest not found. Please install it with: pip install pytest")
        return 1
    except Exception as e:
        print(f"❌ Error running frontend tests: {e}")
        return 1


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "api":
            exit_code = run_api_tests()
        elif sys.argv[1] == "frontend":
            exit_code = run_frontend_tests()
        else:
            print("Usage: python run_tests.py [api|frontend]")
            sys.exit(1)
    else:
        exit_code = run_tests()
    
    sys.exit(exit_code)