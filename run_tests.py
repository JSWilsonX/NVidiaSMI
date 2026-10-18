"""
Test runner script for NVIDIA GPU Monitor
Run with: python run_tests.py
"""
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def main():
    """Run all tests"""
    print("Running NVIDIA GPU Monitor Tests...")
    print("=" * 50)
    
    # Try to import pytest
    try:
        import pytest
    except ImportError:
        print("pytest not installed. Installing with pip...")
        import subprocess
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pytest'])
        import pytest
    
    # Run tests
    exit_code = pytest.main(['-v', '--tb=short', 'tests/'])
    
    print("=" * 50)
    if exit_code == 0:
        print("All tests passed! ✓")
    else:
        print(f"Some tests failed (exit code: {exit_code}) ✗")
    
    return exit_code


if __name__ == '__main__':
    sys.exit(main())