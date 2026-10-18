"""
NVIDIA GPU Monitor - Main Entry Point
A modern dashboard for monitoring NVIDIA GPU status

Usage:
    python main.py
"""
import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from app import GPUMonitorApp


def main():
    """Main entry point"""
    print("Starting NVIDIA GPU Monitor...")
    
    # Check for nvidia-smi availability
    import subprocess
    try:
        result = subprocess.run(['nvidia-smi'], capture_output=True, timeout=3)
        if result.returncode == 0:
            print(f"NVIDIA-SMI found: {result.stdout.split(chr(10))[0] if result.stdout else ''}")
        else:
            print("Warning: nvidia-smi command failed")
    except FileNotFoundError:
        print("Warning: nvidia-smi not found. Please install NVIDIA drivers.")
    except Exception as e:
        print(f"Note: Could not check nvidia-smi: {e}")
    
    # Run the application
    app = GPUMonitorApp()
    return app.run()


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nApplication terminated by user")
        sys.exit(0)