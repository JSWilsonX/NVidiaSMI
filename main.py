import sys

from src.app import GPUMonitorApp


def main():
    """Main entry point"""
    print("Starting NVIDIA GPU Monitor...")
    
    # Check for nvidia-smi availability
    try:
        import subprocess
        
        result = subprocess.run(
            ['nvidia-smi'], 
            capture_output=True,
            timeout=3
        )
        
        # Handle both bytes and str output from different Python versions
        if isinstance(result.stdout, bytes):
            stdout_str = result.stdout.decode('utf-8', errors='ignore')
        else:
            stdout_str = str(result.stdout) if result.stdout else ''
        
        if result.returncode == 0:
            print(f"NVIDIA-SMI found: {stdout_str.split(chr(10))[0] if stdout_str else ''}")
            
            # Parse and display the raw output
            lines = stdout_str.split('\n')
            print("\n=== Raw nvidia-smi Output (first 20 lines) ===")
            for i, line in enumerate(lines[:20]):
                print(f"{i}: {line}")
        else:
            print("Warning: nvidia-smi command failed")
            
    except FileNotFoundError:
        print("Warning: nvidia-smi not found. Please install NVIDIA drivers.")
    except Exception as e:
        # Handle the error gracefully - this might be a bytes issue
        try:
            if 'result' in locals() and hasattr(result, 'stdout') and isinstance(result.stdout, bytes):
                stdout_str = result.stdout.decode('utf-8', errors='ignore')
            else:
                stdout_str = str(e) if e else ''
            print(f"Note: Could not check nvidia-smi properly: {e}")
        except Exception as inner_e:
            print(f"Note: Could not check nvidia-smi (error handling issue): {inner_e}")
    
    # Run the application
    print("\nStarting GUI application...")
    app = GPUMonitorApp()
    return app.run()


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nApplication terminated by user")
        sys.exit(0)