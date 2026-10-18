"""
Parser for nvidia-smi command output
"""
import subprocess
import re
from typing import List, Optional
from .gpu_data import GPUInfo, ProcessInfo


class NVIDIASMIParser:
    """Parses nvidia-smi output and extracts structured data"""
    
    @staticmethod
    def run_nvidia_smi() -> str:
        """Execute nvidia-smi command and return raw output"""
        try:
            result = subprocess.run(
                ['nvidia-smi'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                return result.stdout
            else:
                print(f"Error running nvidia-smi: {result.stderr}")
                return ""
        except FileNotFoundError:
            print("nvidia-smi command not found. Please install NVIDIA drivers.")
            return ""
        except Exception as e:
            print(f"Exception running nvidia-smi: {e}")
            return ""
    
    @classmethod
    def parse(cls) -> tuple[List[GPUInfo], List[ProcessInfo]]:
        """Parse the complete nvidia-smi output"""
        output = cls.run_nvidia_smi()
        
        if not output:
            return [], []
        
        lines = output.split('\n')
        gpus = []
        current_gpu = None
        processes = []
        
        # Parse line by line
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            
            # Check if this is a new GPU entry header (like: |   0  Tesla PG500-216              TCC   | ...)
            if re.match(r'\|\s*\d+\s+\S+', line) and 'GPU' not in line:
                current_gpu = cls._parse_gpu_header(line)
                if current_gpu:
                    gpus.append(current_gpu)
            
            # Parse details line (fan, temp, perf, power, memory, utilization)
            elif current_gpu and (
                re.search(r'\d+%|\d+C|Perf|W / W', line) or
                'Memory-Usage' in line
            ):
                current_gpu = cls._parse_details_line(line, current_gpu)
            
            # Process information header
            elif '| Processes:' in line:
                processes = cls._parse_processes(lines[i:])
                break
            
            i += 1
        
        # Assign processes to GPUs
        for proc in processes:
            for gpu in gpus:
                if gpu.gpu_id == proc.gpu_id:
                    gpu.processes.append(proc)
                    break
        
        return gpus, processes
    
    @staticmethod
    def _parse_gpu_header(line: str) -> Optional[GPUInfo]:
        """Parse a single GPU header line"""
        # Pattern to match the main GPU info lines
        # Example: |   0  Tesla PG500-216              TCC   | 00000000:04:00.0 Off |                    0 |
        
        pattern = r'\|\s*(\d+)\s+(\S.*?)\s+(TCC|WDDM)\s*\|\s+([\da-fA-F:]+)\s+(Off|On|N/A)\s*\|\s*(\d*)\s*\|'
        match = re.search(pattern, line)
        
        if not match:
            return None
        
        try:
            gpu_id = int(match.group(1))
            name = match.group(2).strip()
            mode = match.group(3)  # TCC or WDDM
            bus_id = match.group(4)
            display_mode = match.group(5)
            
            return GPUInfo(
                gpu_id=gpu_id,
                name=name,
                bus_id=bus_id,
                display_mode=display_mode,
                fan_speed=None,
                temperature=None,
                performance_state='N/A',
                power_usage=None,
                power_limit=None,
                memory_used=0,
                memory_total=0,
                gpu_utilization=0,
                compute_mode='Default'
            )
        except (ValueError, IndexError):
            return None
    
    @staticmethod
    def _parse_details_line(line: str, gpu_info: GPUInfo) -> GPUInfo:
        """Parse the details line with fan, temp, perf, power, memory, utilization"""
        # Example: |  0%   46C    P0              45W / 350W |    955MiB / 24576MiB |      9%      Default |
        
        # Extract fan speed
        fan_match = re.search(r'(\d+)%\s+', line)
        if fan_match:
            gpu_info.fan_speed = int(fan_match.group(1))
        
        # Extract temperature
        temp_match = re.search(r'(\d+)C\s+', line)
        if temp_match:
            gpu_info.temperature = int(temp_match.group(1))
        
        # Extract performance state
        perf_match = re.search(r'\s(P\d+)\s', line)
        if perf_match:
            gpu_info.performance_state = perf_match.group(1)
        
        # Extract power (usage/capacity)
        power_match = re.search(r'(\d+(?:\.\d+)?)W\s*/\s*(\d+(?:\.\d+)?)W', line)
        if power_match:
            gpu_info.power_usage = float(power_match.group(1))
            gpu_info.power_limit = float(power_match.group(2))
        
        # Extract memory usage
        mem_match = re.search(r'(\d+)\s*MiB\s*/\s*(\d+)\s*MiB', line)
        if mem_match:
            gpu_info.memory_used = int(mem_match.group(1))
            gpu_info.memory_total = int(mem_match.group(2))
        
        # Extract GPU utilization
        util_match = re.search(r'(\d+)%\s+', line)
        if util_match:
            gpu_info.gpu_utilization = int(util_match.group(1))
        
        return gpu_info
    
    @staticmethod
    def _parse_processes(lines: List[str]) -> List[ProcessInfo]:
        """Parse the processes section"""
        processes = []
        
        # Find the start of process data (after header)
        start_idx = None
        for i, line in enumerate(lines):
            if 'GPU   GI   CI' in line:
                start_idx = i + 2  # Skip header and separator lines
                break
        
        if start_idx is None:
            return processes
        
        for i in range(start_idx, len(lines)):
            line = lines[i].strip()
            
            # Check for end of processes section (empty line or new section)
            if not line or line.startswith('+'):
                break
            
            # Parse process line
            # Example: |    1   N/A  N/A      2896    C+G   ...crosoft\Edge\Application\msedge.exe    N/A      |
            proc_pattern = r'\|\s*(\d+)\s+(\S+)\s+(\S+)\s+(\d+)\s+(\S+)\s+(.+?)\s+(\S+)\s*\|'
            match = re.search(proc_pattern, line)
            
            if match:
                try:
                    gpu_id = int(match.group(1))
                    pid = int(match.group(4))
                    process_type = match.group(5)
                    process_name = match.group(6).strip()
                    
                    # Parse memory usage
                    mem_str = match.group(7).strip()
                    memory_usage = None
                    if mem_str != 'N/A' and mem_str.isdigit():
                        memory_usage = int(mem_str)
                    
                    processes.append(ProcessInfo(
                        gpu_id=gpu_id,
                        pid=pid,
                        process_type=process_type,
                        process_name=process_name,
                        memory_usage=memory_usage
                    ))
                except (ValueError, IndexError):
                    continue
        
        return processes


if __name__ == '__main__':
    # Test the parser
    gpus, processes = NVIDIASMIParser.parse()
    
    print(f"Found {len(gpus)} GPU(s):")
    for gpu in gpus:
        print(f"\nGPU {gpu.gpu_id}: {gpu.name}")
        print(f"  Temperature: {gpu.temperature}°C")
        print(f"  Utilization: {gpu.gpu_utilization}%")
        print(f"  Memory: {gpu.memory_used}/{gpu.memory_total} MiB")
    
    if processes:
        print(f"\nFound {len(processes)} process(es) using GPU(s)")