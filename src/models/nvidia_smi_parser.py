    @staticmethod
    def run_nvidia_smi() -> str:
        """Execute nvidia-smi command and return raw output"""
        try:
            result = subprocess.run(
                ['nvidia-smi'],
                capture_output=True,
                text=False,  # Get bytes directly
                timeout=10
            )
            if result.returncode == 0:
                # Handle both bytes and str output from different Python versions
                if isinstance(result.stdout, bytes):
                    return result.stdout.decode('utf-8', errors='ignore')
                else:
                    return str(result.stdout)
            else:
                print(f"Error running nvidia-smi: {result.stderr}")
                return ""
        except FileNotFoundError:
            print("nvidia-smi command not found. Please install NVIDIA drivers.")
            return ""
        except Exception as e:
            print(f"Exception running nvidia-smi: {e}")
            return ""