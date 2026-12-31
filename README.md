# Sensor Logic Tests (SWYNEX Task 03)

Automated validation suite for testing sensor monitoring logic against missing samples, non-finite inputs, and out-of-range values using Python's standard library (`csv`, `json`, `math`).

## Original-to-Output Workflow

```text
practice-data.csv ──┐
                    ├──> test_sensor_logic.py ──> test_results.txt
mock-input.json ────┘                       └──> validation_results.csv