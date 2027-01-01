"""
Parser for nvidia-smi command output
"""
from __future__ import annotations

import subprocess
import re
import xml.etree.ElementTree as ET
from src.models.nvapi_thermal import get_nvapi_memory_temperatures


class NVIDIASMIParser:
    """Parses nvidia-smi output and extracts structured data"""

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

    @staticmethod
    def get_memory_temperatures() -> dict[int, int]:
        """Get GPU memory/junction temperatures via NVML query."""
        try:
            result = subprocess.run(
                [
                    'nvidia-smi',
                    '--query-gpu=index,temperature.memory',
                    '--format=csv,noheader,nounits'
                ],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode != 0:
                return {}

            temperatures = {}
            for line in result.stdout.splitlines():
                parts = [part.strip() for part in line.split(',', 1)]
                if len(parts) != 2:
                    continue
                try:
                    gpu_id = int(parts[0])
                    temperature = int(parts[1])
                    temperatures[gpu_id] = temperature
                except (ValueError, TypeError):
                    continue
            return temperatures
        except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
            return {}

    @staticmethod
    def get_max_operating_temperatures() -> dict[int, int]:
        """Get NVIDIA GPU max operating temperatures via NVML query."""
        try:
            detailed = subprocess.run(
                ['nvidia-smi', '-q', '-x'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if detailed.returncode == 0:
                root = ET.fromstring(detailed.stdout)
                temperatures = {}
                for gpu_id, gpu in enumerate(root.findall('gpu')):
                    temperature_node = gpu.find('./temperature/gpu_temp_max_gpu_threshold')
                    if temperature_node is None or temperature_node.text is None:
                        continue
                    match = re.search(r'(\d+(?:\.\d+)?)', temperature_node.text)
                    if match:
                        temperatures[gpu_id] = int(float(match.group(1)))
                if temperatures:
                    return temperatures

            result = subprocess.run(
                [
                    'nvidia-smi',
                    '--query-gpu=index,temperature.gpu.tlimit',
                    '--format=csv,noheader,nounits'
                ],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode != 0:
                return {}

            temperatures = {}
            for line in result.stdout.splitlines():
                parts = [part.strip() for part in line.split(',', 1)]
                if len(parts) != 2:
                    continue
                try:
                    gpu_id = int(parts[0])
                    temperature = int(float(parts[1]))
                    temperatures[gpu_id] = temperature
                except (ValueError, TypeError):
                    continue
            return temperatures
        except (FileNotFoundError, subprocess.TimeoutExpired, OSError, ET.ParseError):
            return {}

    @classmethod
    def parse(cls) -> tuple:
        """Parse the complete nvidia-smi output"""
        output = cls.run_nvidia_smi()

        if not output:
            # Return sample data for testing when no GPU available
            return cls._get_sample_data()

        lines = output.split('\n')
        gpus = []
        current_gpu = None
        processes = []

        # Parse line by line
        i = 0
        while i < len(lines):
            line = lines[i].strip()

            # Check if this is a new GPU entry header (like: |   0  Tesla PG500-216              TCC   | ...)
            if cls._is_gpu_header_line(line):
                current_gpu = cls._parse_gpu_header(line)
                if current_gpu:
                    gpus.append(current_gpu)

            # Parse details line (fan, temp, perf, power, memory, utilization)
            elif current_gpu and cls._is_details_line(line):
                current_gpu = cls._parse_details_line(line, current_gpu)

            # Process information header
            elif '| Processes:' in line:
                processes = cls._parse_processes(lines[i:])
                break

            i += 1

        nvml_temperatures = cls.get_memory_temperatures()
        max_operating_temperatures = cls.get_max_operating_temperatures()
        gpu_names = {gpu['gpu_id']: gpu['name'] for gpu in gpus}
        gpu_bus_ids = {gpu['gpu_id']: gpu['bus_id'] for gpu in gpus}
        nvapi_temperatures = get_nvapi_memory_temperatures(gpu_names, gpu_bus_ids)

        for gpu in gpus:
            gpu_id = gpu['gpu_id']
            gpu['memory_temperature'] = (
                nvapi_temperatures.get(gpu_id)
                or nvml_temperatures.get(gpu_id)
            )
            gpu['max_operating_temp'] = max_operating_temperatures.get(gpu_id)

        # NvAPI may not expose an adapter handle for every nvidia-smi GPU.
        # For identical GPUs, use the only matching NvAPI result as a fallback.
        for gpu in gpus:
            if gpu['memory_temperature'] is not None:
                continue
            matching_temperatures = [
                temperature
                for source_id, temperature in nvapi_temperatures.items()
                if gpu_names.get(source_id, '').lower() == gpu['name'].lower()
            ]
            if len(matching_temperatures) == 1:
                gpu['memory_temperature'] = matching_temperatures[0]

        # Assign processes to GPUs
        for proc in processes:
            for gpu in gpus:
                if gpu['gpu_id'] == proc['gpu_id']:
                    gpu['processes'].append(proc)
                    break

        return gpus, processes

    @staticmethod
    def _is_gpu_header_line(line: str) -> bool:
        """Check if line is a GPU header line"""
        return bool(re.match(r'\|\s*\d+\s+\S+', line)) and 'GPU' not in line

    @staticmethod
    def _parse_gpu_header(line: str) -> dict | None:
        """Parse a single GPU header line"""
        # Example line: |   0  Tesla PG500-216              TCC   | 00000000:04:00.0 Off |                    0 |
        # Example line: |   1  NVIDIA GeForce RTX 3090      WDDM  | 00000000:0A:00.0  On |                  N/A |
        pattern = r'\|\s*(\d+)\s+(\S.*?)\s+(TCC|WDDM)\s*\|\s+([\da-fA-F:\.]+)\s+(Off|On|N/A)\s*\|\s*(\S*)\s*\|'
        match = re.search(pattern, line)

        if not match:
            return None

        try:
            gpu_id = int(match.group(1))
            name = match.group(2).strip()
            mode = match.group(3)  # TCC or WDDM
            bus_id = match.group(4)
            display_mode = match.group(5)

            return {
                'gpu_id': gpu_id,
                'name': name,
                'bus_id': bus_id,
                'display_mode': display_mode,
                'fan_speed': None,
                'temperature': None,
                'memory_temperature': None,
                'max_operating_temp': None,
                'performance_state': 'N/A',
                'power_usage': None,
                'power_limit': None,
                'memory_used': 0,
                'memory_total': 0,
                'gpu_utilization': 0,
                'compute_mode': 'Default',
                'processes': []
            }
        except (ValueError, IndexError):
            return None

    @staticmethod
    def _is_details_line(line: str) -> bool:
        """Check if line is a details line"""
        return (
            bool(re.search(r'\d+%|\d+C|Perf|W / W', line)) or
            'Memory-Usage' in line
        )

    @staticmethod
    def _parse_details_line(line: str, gpu_info: dict) -> dict:
        """Parse the details line with fan, temp, perf, power, memory, utilization"""
        # Split line by '|' to separate columns safely
        parts = [p.strip() for p in line.split('|')]
        if len(parts) >= 4:
            col1 = parts[1] # e.g. "N/A   29C    P0              34W / 250W" or "0%   53C    P8              41W / 350W"
            col2 = parts[2] # e.g. "30693MiB / 32768MiB"
            col3 = parts[3] # e.g. "0%      Default" or "N/A"

            # Extract fan speed from col1 if present (starts with N/A or digit + '%')
            fan_match = re.search(r'(N/A|\d+%)', col1)
            if fan_match:
                fan_str = fan_match.group(1)
                if fan_str != 'N/A' and fan_str.endswith('%'):
                    gpu_info['fan_speed'] = int(fan_str[:-1])
                else:
                    gpu_info['fan_speed'] = None

            # Extract temperature
            temp_match = re.search(r'(\d+)C', col1)
            if temp_match:
                gpu_info['temperature'] = int(temp_match.group(1))

            # Extract performance state
            perf_match = re.search(r'\b(P\d+)\b', col1)
            if perf_match:
                gpu_info['performance_state'] = perf_match.group(1)

            # Extract power (usage/capacity)
            power_match = re.search(r'(\d+(?:\.\d+)?)W\s*/\s*(\d+(?:\.\d+)?)W', col1)
            if power_match:
                gpu_info['power_usage'] = float(power_match.group(1))
                gpu_info['power_limit'] = float(power_match.group(2))

            # Extract memory usage from col2
            mem_match = re.search(r'(\d+)\s*MiB\s*/\s*(\d+)\s*MiB', col2)
            if mem_match:
                gpu_info['memory_used'] = int(mem_match.group(1))
                gpu_info['memory_total'] = int(mem_match.group(2))

            # Extract GPU utilization from col3
            util_match = re.search(r'(\d+)%', col3)
            if util_match:
                gpu_info['gpu_utilization'] = int(util_match.group(1))

        return gpu_info

    @staticmethod
    def _parse_processes(lines: list) -> list:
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

                    processes.append({
                        'gpu_id': gpu_id,
                        'pid': pid,
                        'process_type': process_type,
                        'process_name': process_name,
                        'memory_usage': memory_usage
                    })
                except (ValueError, IndexError):
                    continue

        return processes

    @staticmethod
    def _get_sample_data() -> tuple:
        """Return sample GPU data for testing when nvidia-smi is unavailable"""
        gpus = [
            {
                'gpu_id': 0,
                'name': 'Tesla PG500-216',
                'bus_id': '00000000:04:00.0',
                'display_mode': 'Off',
                'fan_speed': 0,
                'temperature': 35,
                'memory_temperature': 42,
                'max_operating_temp': 83,
                'performance_state': 'P0',
                'power_usage': 21.0,
                'power_limit': 250.0,
                'memory_used': 1,
                'memory_total': 32768,
                'gpu_utilization': 0,
                'compute_mode': 'Default',
                'processes': []
            },
            {
                'gpu_id': 1,
                'name': 'NVIDIA GeForce RTX 3090',
                'bus_id': '00000000:0A:00.0',
                'display_mode': 'On',
                'fan_speed': 0,
                'temperature': 46,
                'memory_temperature': 58,
                'max_operating_temp': 93,
                'performance_state': 'P0',
                'power_usage': 45.0,
                'power_limit': 350.0,
                'memory_used': 955,
                'memory_total': 24576,
                'gpu_utilization': 9,
                'compute_mode': 'Default',
                'processes': []
            }
        ]
        
        processes = [
            {
                'gpu_id': 1,
                'pid': 2896,
                'process_type': 'C+G',
                'process_name': 'msedge.exe',
                'memory_usage': None
            },
            {
                'gpu_id': 1,
                'pid': 6264,
                'process_type': 'C+G',
                'process_name': 'Bionic.exe',
                'memory_usage': None
            }
        ]
        
        return gpus, processes


if __name__ == '__main__':
    # Test the parser
    gpus, processes = NVIDIASMIParser.parse()

    print(f"Found {len(gpus)} GPU(s):")
    for gpu in gpus:
        print(f"\nGPU {gpu['gpu_id']}: {gpu['name']}")
        print(f"  Temperature: {gpu['temperature']}°C")
        print(f"  Utilization: {gpu['gpu_utilization']}%")
        print(f"  Memory: {gpu['memory_used']}/{gpu['memory_total']} MiB")

    if processes:
        print(f"\nFound {len(processes)} process(es) using GPU(s)")