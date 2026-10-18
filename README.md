# NVIDIA GPU Monitor

A modern, elegant Windows application for monitoring NVIDIA GPU status with real-time metrics and historical data visualization.

![Preview](preview.png)

## Features

- **Dashboard View**: Real-time GPU metrics displayed in elegant gauges and progress bars
  - Fan speed monitoring
  - Temperature tracking  
  - Memory usage visualization
  - Power consumption monitoring
  - GPU utilization display

- **Process Tab**: Detailed process information showing which applications are using your GPU
  - Process name and PID
  - Process type (C+G, C, G)
  - Memory usage per process

- **Monitoring Tab**: Historical graphs of GPU metrics over time
  - Real-time line charts for utilization, memory, temperature, and power
  - Automatic history retention

## Installation

```bash
# Clone or navigate to the project directory
cd C:\Workspace\NVidiaSMI

# Install dependencies
pip install -r requirements.txt
```

Optional: For enhanced matplotlib graphs:
```bash
pip install matplotlib>=3.7.0 numpy>=1.24.0
```

## Usage

```bash
python main.py
```

Or simply double-click `main.py` if Python is properly configured on your system.

## Configuration

Edit `app_config.json` to customize:

- Update interval (default: 1000ms)
- Theme colors
- History retention points

Example configuration:
```json
{
    "update_interval_ms": 1000,
    "history_points": 300,
    "theme": {
        "primary_color": "#00d4ff",
        "bg_color": "#0a0a12"
    }
}
```

## Requirements

- Windows operating system
- NVIDIA GPU with drivers installed
- Python 3.8+
- nvidia-smi command-line tool (included with NVIDIA drivers)

## Project Structure

```
NVidiaSMI/
├── src/
│   ├── models/           # Data models and parser
│   │   ├── gpu_data.py
│   │   └── nvidia_smi_parser.py
│   ├── utils/            # Utility functions
│   │   ├── config.py
│   │   └── helpers.py
│   ├── ui/
│   │   ├── widgets/      # UI components
│   │   │   ├── gauges.py
│   │   │   ├── progress_bar.py
│   │   │   ├── gpu_card.py
│   │   │   ├── tabs.py
│   │   │   └── main_window.py
│   │   └── __init__.py
│   ├── app.py            # Main application logic
│   └── __init__.py
├── main.py               # Application entry point
├── requirements.txt      # Python dependencies
└── app_config.json       # Application configuration
```

## License

MIT License - Feel free to use and modify as needed.

## Acknowledgments

- Uses nvidia-smi for GPU data collection
- Built with PyQt6 for modern UI