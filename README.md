# RISC-V Instruction Simulator

[![Tests](https://github.com/Ykpern/riscv-instruction-simulator/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/riscv-instruction-simulator/actions/workflows/tests.yml)

An instruction-set simulator exposes register changes that are normally hidden behind compiled code. This small RISC-V-inspired subset concentrates on arithmetic and control of the zero register.

## How it works

The CPU implements a limited set of instruction forms and keeps x0 fixed. The trace records accepted and rejected operations. The independent register hazard analysis identifies reads of registers previously written in the trace and reports producer/consumer distance; it does not model a physical pipeline.

### Register dependency accounting

The hazard module parses the supported arithmetic subset and identifies read-after-write dependencies by tracking the most recent writer of each register.

```mermaid
flowchart TD
    A["Instruction text sequence"] --> B["Split operation and operands"]
    B --> C{"Supported form and register names?"}
    C -->|No| D["Record invalid instruction"]
    C -->|Yes| E["Identify registers read and destination"]
    E --> F{"A read register has a prior writer?"}
    F -->|Yes| G["Record producer, consumer and instruction distance"]
    F -->|No| H["No dependency recorded"]
    G --> I{"Destination is x0?"}
    H --> I
    I -->|Yes| J["Do not track zero-register write"]
    I -->|No| K["Update latest writer"]
    J --> L{"More instructions?"}
    K --> L
    D --> L
    L -->|Yes| B
    L -->|No| M["RAW hazards and invalid instruction count"]
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/riscv-instruction-simulator.git
cd riscv-instruction-simulator
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`instructions` contains strings from the implemented subset, such as `addi`, `add` and `sub` forms.

| Field | Shape in the fixture |
| --- | --- |
| `instructions` | array (5 items; string) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "instructions": [
    "addi x1,x0,10",
    "addi x2,x0,3",
    "sub x3,x1,x2",
    "addi x0,x0,8",
    "bad x1,x2,x3"
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `zero_register` | Core x0 value | `0` |
| `rejected` | Unsupported or invalid instructions | `1` |
| `engineering_analysis.raw_hazards` | Detected register dependencies | `[{"consumer": 2, "producer": 0, "register": "x1", "distance": 2}, {"consumer": 2, "producer": 1, "register": "x2", "distance": 1}]` |

The `engineering_analysis` section comes from `register_hazards.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Write a register and use it immediately in a supported arithmetic instruction; inspect the reported data dependency.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`register_cpu.py`](register_cpu.py) | Execute supported register operations. |
| [`instruction_trace.py`](instruction_trace.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`register_hazards.py`](register_hazards.py) | Inspect read-after-write dependencies. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `register_hazards.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_register_hazards.py`](test_register_hazards.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['invalid'], 1)
self.assertEqual(len(report['raw_hazards']), 2)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_register_cpu.py
python test_instruction_trace.py
python test_server.py
python test_register_hazards.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

This is not a complete RISC-V emulator, architecture compliance test or pipeline simulator.
