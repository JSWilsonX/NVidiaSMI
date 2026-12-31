import ctypes
from ctypes import wintypes
from typing import Dict, Optional


NVAPI_INITIALIZE = 0x0150E828
NVAPI_ENUM_PHYSICAL_GPUS = 0xE5AC921F
NVAPI_GET_BUS_ID = 0x1BE0B8E5
NVAPI_GET_THERMAL_SENSORS = 0x65FE3AAD


class NvThermalSensors(ctypes.Structure):
    _pack_ = 8
    _fields_ = [
        ("version", wintypes.UINT),
        ("mask", wintypes.UINT),
        ("reserved", wintypes.INT * 8),
        ("temperatures", wintypes.INT * 32),
    ]


def _get_nvapi_interface(nvapi: ctypes.WinDLL, interface_id: int) -> Optional[int]:
    query = ctypes.CFUNCTYPE(ctypes.c_void_p, wintypes.UINT)(
        ("nvapi_QueryInterface", nvapi)
    )
    address = query(interface_id)
    return address or None


def thermal_sensor_index(name: str) -> int:
    name_lower = name.lower()
    if "rtx 50" in name_lower or "rtx pro" in name_lower:
        return 2
    if "rtx 40" in name_lower:
        return 7
    if "rtx 30" in name_lower:
        return 9
    return -1


def extract_memory_junction_temperature(
    sensors: NvThermalSensors,
    gpu_name: str,
) -> Optional[int]:
    sensor_index = thermal_sensor_index(gpu_name)
    if sensor_index < 0:
        return None
    raw = sensors.temperatures[sensor_index]
    if raw <= 0:
        return None
    temperature = round(raw / 256.0)
    return temperature if 0 < temperature < 200 else None


def nvapi_thermal_sensors_version() -> int:
    return (2 << 16) | ctypes.sizeof(NvThermalSensors)


def get_nvapi_memory_temperatures(
    gpu_names: Optional[Dict[int, str]] = None,
    gpu_bus_ids: Optional[Dict[int, str]] = None,
) -> Dict[int, int]:
    if not __import__("sys").platform.startswith("win"):
        return {}

    nvapi = None
    if ctypes.sizeof(ctypes.c_void_p) == 8:
        try:
            nvapi = ctypes.WinDLL("nvapi64.dll")
        except OSError:
            return {}
    else:
        try:
            nvapi = ctypes.WinDLL("nvapi.dll")
        except OSError:
            return {}

    initialize_address = _get_nvapi_interface(nvapi, NVAPI_INITIALIZE)
    if initialize_address is None:
        return {}

    initialize = ctypes.CFUNCTYPE(wintypes.INT)(initialize_address)
    if initialize() != 0:
        return {}

    enum_address = _get_nvapi_interface(nvapi, NVAPI_ENUM_PHYSICAL_GPUS)
    bus_id_address = _get_nvapi_interface(nvapi, NVAPI_GET_BUS_ID)
    sensors_address = _get_nvapi_interface(nvapi, NVAPI_GET_THERMAL_SENSORS)
    if enum_address is None or sensors_address is None:
        return {}

    enum_gpus = ctypes.CFUNCTYPE(
        wintypes.INT,
        ctypes.POINTER(ctypes.c_void_p),
        ctypes.POINTER(wintypes.INT),
    )(enum_address)
    get_sensors = ctypes.CFUNCTYPE(
        wintypes.INT,
        ctypes.c_void_p,
        ctypes.POINTER(NvThermalSensors),
    )(sensors_address)
    get_bus_id = None
    if bus_id_address is not None:
        get_bus_id = ctypes.CFUNCTYPE(
            wintypes.INT,
            ctypes.c_void_p,
            ctypes.POINTER(wintypes.UINT),
        )(bus_id_address)

    gpu_handles = (ctypes.c_void_p * 64)()
    gpu_count = wintypes.INT()
    if enum_gpus(gpu_handles, ctypes.byref(gpu_count)) != 0:
        return {}

    temperatures = {}
    for nvapi_id in range(gpu_count.value):
        gpu_id = nvapi_id
        if get_bus_id is not None and gpu_bus_ids:
            bus_id = wintypes.UINT()
            if get_bus_id(gpu_handles[nvapi_id], ctypes.byref(bus_id)) == 0:
                for candidate_id, candidate_bus_id in gpu_bus_ids.items():
                    if candidate_bus_id and candidate_bus_id.upper().endswith(
                        f":{bus_id.value:02X}:00.0"
                    ):
                        gpu_id = candidate_id
                        break

        gpu_name = gpu_names.get(gpu_id, "") if gpu_names else ""
        mask = 0

        for bit in range(32):
            candidate_mask = 1 << bit
            sensors = NvThermalSensors()
            sensors.version = nvapi_thermal_sensors_version()
            sensors.mask = candidate_mask
            if get_sensors(gpu_handles[nvapi_id], ctypes.byref(sensors)) == 0:
                mask |= candidate_mask

        if mask == 0:
            continue

        sensors = NvThermalSensors()
        sensors.version = nvapi_thermal_sensors_version()
        sensors.mask = mask
        if get_sensors(gpu_handles[nvapi_id], ctypes.byref(sensors)) == 0:
            temperature = extract_memory_junction_temperature(sensors, gpu_name)
            if temperature is not None:
                temperatures[gpu_id] = temperature

    return temperatures
