    # Check for nvidia-smi availability
    import subprocess
    try:
        result = subprocess.run(
            ['nvidia-smi'], 
            capture_output=True,
            timeout=3
        )
        
        # Handle both bytes and str output from different Python versions
        if isinstance(result.stdout, bytes):
            stdout_str = result.stdout.decode('utf-8', errors='ignore')
        else:
            stdout_str = result.stdout
        
        if result.returncode == 0:
            print(f"NVIDIA-SMI found: {stdout_str.split(chr(10))[0] if stdout_str else ''}")
        else:
            print("Warning: nvidia-smi command failed")
    except FileNotFoundError:
        print("Warning: nvidia-smi not found. Please install NVIDIA drivers.")
    except Exception as e:
        # Handle the error gracefully - this might be a bytes issue
        try:
            if hasattr(result, 'stdout') and isinstance(result.stdout, bytes):
                stdout_str = result.stdout.decode('utf-8', errors='ignore')
            else:
                stdout_str = str(result.stdout) if result else ''
            print(f"Note: Could not check nvidia-smi properly: {e}")
        except Exception:
            print(f"Note: Could not check nvidia-smi (binary data handling issue)")