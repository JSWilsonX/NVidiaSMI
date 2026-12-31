# NVIDIA GPU Monitor

A modern Windows application for monitoring NVIDIA GPU status with real-time metrics, process tracking, and historical data visualization.

![Preview](preview.png)

## Features

- **Monitoring tab** (default view on launch): Tracks GPU history over time
  - Real-time charts for utilization, memory, temperature, and power
  - Configurable history retention (5, 15, 30, or 60 minutes via header dropdown)
  - Requires matplotlib for chart rendering

- **Dashboard view**: Real-time GPU telemetry displayed across multiple cards
  - Fan speed, temperature, utilization, memory, and power monitoring
  - Multi-GPU support with per-card metrics
  - Dark themed UI with modern dashboard styling

- **Processes tab**: Shows which applications are using the GPU
  - Process name and PID
  - Process type (C+G, C, G)
  - Memory usage per process

- **Package-ready project**: Includes modern Python packaging metadata via `pyproject.toml`
- **CI**: GitHub Actions runs the full test suite on every push and pull request

## Installation

```bash
# Clone or navigate to the project directory
cd NVidiaSMI

# Install runtime dependencies
python -m pip install -r requirements.txt

# Optional: install the project in editable mode for the console entry point
python -m pip install -e .
```

## Usage

Run the app directly from the project root:

```bash
python main.py
```

The app opens on the **Monitoring** tab by default; use the tab bar to switch between Dashboard, Processes, and Monitoring.

If you installed the package in editable mode, you can also use the command-line entry point:

```bash
gpu-monitor
```

## Configuration

Edit `app_config.json` to customize the app behavior and styling:

- `app_name`
- `update_interval_ms`
- `history_minutes` (5, 15, 30, or 60 minutes)
- theme colors for the dark dashboard UI

Example:

```json
{
  "app_name": "NVIDIA GPU Monitor",
  "update_interval_ms": 1000,
  "history_minutes": 30,
  "theme": {
    "primary_color": "#00d4ff",
    "secondary_color": "#7b2cbf",
    "bg_color": "#0a0a12",
    "panel_bg": "#13131a",
    "text_color": "#e0e0e0",
    "danger_color": "#ff4757",
    "warning_color": "#ffa502",
    "success_color": "#2ed573"
  }
}
```

## Testing

Run the project test suite with either of the following:

```bash
python run_tests.py
```

or:

```bash
pytest tests/ -v
```

The test suite covers app startup, parser logic, model behavior, widget rendering, and integration flow.

## Requirements

- Windows operating system
- NVIDIA GPU with current drivers installed
- Python 3.9+
- `nvidia-smi` command-line tool (included with NVIDIA drivers)

## Project Structure

```text
NVidiaSMI/
├── src/
│   ├── models/
│   │   ├── gpu_data.py
│   │   ├── nvidia_smi_parser.py
│   │   └── nvapi_thermal.py
│   ├── ui/
│   │   ├── widgets/
│   │   │   ├── progress_bar.py
│   │   │   ├── gpu_card.py
│   │   │   ├── tabs.py
│   │   │   └── main_window.py
│   │   └── __init__.py
│   ├── app.py
│   └── __init__.py
├── tests/
│   ├── app_test.py
│   ├── integration_test.py
│   ├── models_test.py
│   ├── nvapi_thermal_test.py
│   ├── parser_test.py
│   ├── widgets_test.py
│   └── __init__.py
├── assets/
│   ├── icon.ico
│   └── icon.png
├── app_config.json
├── main.py
├── pyproject.toml
├── requirements.txt
├── run_tests.py
├── LICENSE
├── preview.png
└── README.md
```

## License

MIT License. Feel free to use and modify the project as needed.

## Acknowledgments

- Uses `nvidia-smi` for GPU data collection
- Built with PyQt6 for the desktop UI
- Uses matplotlib for historical monitoring charts
- Test suite powered by pytest