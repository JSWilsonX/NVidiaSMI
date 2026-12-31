import ctypes


def test_nvapi_thermal_structure_layout():
    from src.models.nvapi_thermal import NvThermalSensors, nvapi_thermal_sensors_version

    assert ctypes.sizeof(NvThermalSensors) == 168
    assert nvapi_thermal_sensors_version() == 0x200A8


def test_thermal_sensor_indices():
    from src.models.nvapi_thermal import thermal_sensor_index

    assert thermal_sensor_index("NVIDIA GeForce RTX 3090") == 9
    assert thermal_sensor_index("NVIDIA GeForce RTX 4090") == 7
    assert thermal_sensor_index("NVIDIA RTX PRO 6000 Blackwell") == 2
    assert thermal_sensor_index("Tesla PG500-216") == -1


def test_extract_3090_memory_junction_temperature():
    from src.models.nvapi_thermal import NvThermalSensors, extract_memory_junction_temperature

    sensors = NvThermalSensors()
    sensors.temperatures[9] = 62 * 256

    assert extract_memory_junction_temperature(
        sensors,
        "NVIDIA GeForce RTX 3090"
    ) == 62


def test_tesla_does_not_use_unknown_memory_sensor():
    from src.models.nvapi_thermal import NvThermalSensors, extract_memory_junction_temperature

    sensors = NvThermalSensors()
    sensors.temperatures[9] = 64 * 256

    assert extract_memory_junction_temperature(
        sensors,
        "Tesla PG500-216"
    ) is None
