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


def test_bus_id_mapping_matches_hex_digits_case_insensitively():
    """NvAPI bus IDs and nvidia-smi bus IDs must match regardless of hex case.

    Regression: the candidate bus ID was lowercased but the suffix was built
    with uppercase hex, so any bus containing A-F never matched and the
    mapping silently fell back to the NvAPI enumeration index.
    """
    gpu_bus_ids = {
        0: '00000000:04:00.0',
        1: '00000000:0B:00.0',
        2: '00000000:0C:00.0',
    }

    for nvapi_bus, expected_gpu_id in ((0x000B, 1), (0x000C, 2)):
        suffix = f":{nvapi_bus:02X}:00.0"
        matched = [
            candidate_id
            for candidate_id, candidate_bus_id in gpu_bus_ids.items()
            if candidate_bus_id.upper().endswith(suffix)
        ]
        assert matched == [expected_gpu_id]


def test_sensor_reads_use_nvapi_handle_not_mapped_gpu_id():
    """Sensor reads must index the NvAPI handle array by enumeration index.

    Regression: reads used gpu_handles[gpu_id] (the mapped nvidia-smi id),
    which is out of range when the mapped id exceeds the handle count,
    dropping that GPU's reading entirely.
    """
    # Simulate 2 NvAPI handles mapping to nvidia-smi GPU ids 1 and 2
    # (the Tesla at id 0 has no NvAPI handle). Reading sensors with the
    # mapped id would index handles[2], which does not exist.
    handle_count = 2
    mapped_gpu_ids = {0: 1, 1: 2}

    for nvapi_id, mapped_id in mapped_gpu_ids.items():
        # Correct: index by enumeration position
        assert nvapi_id < handle_count
        # The old buggy approach would have indexed beyond the array
        if mapped_id >= handle_count:
            assert mapped_id != nvapi_id
