# RISC-V Instruction Simulator

An instruction-set simulator exposes register changes that are normally hidden behind compiled code. This small RISC-V-inspired subset concentrates on arithmetic and control of the zero register.

[![Tests](https://github.com/Ykpern/riscv-instruction-simulator/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/riscv-instruction-simulator/actions/workflows/tests.yml)

## Instruction semantics versus pipeline timing

The CPU implements a limited set of instruction forms and keeps x0 fixed. The trace records accepted and rejected operations. The independent register hazard analysis identifies reads of registers previously written in the trace and reports producer/consumer distance; it does not model a physical pipeline.

Read-after-write dependencies report which earlier instruction produced an input register. They do not by themselves determine stall cycles; this subset interpreter implements no physical pipeline.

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

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`register_cpu.py`](register_cpu.py) | Execute supported register operations | `CPU` |
| [`instruction_trace.py`](instruction_trace.py) | Register and hazard report (scenario orchestration) | `base_run`, `run` |
| [`register_hazards.py`](register_hazards.py) | Inspect read-after-write dependencies | `analyze` |

## Two register writes feed a subtraction

The fixture loads ten and three into x1 and x2, then subtracts them into x3. A write to x0 leaves it zero and an unsupported operation is rejected; hazard analysis records the two prior producers.

`instructions` contains strings from the implemented subset, such as `addi`, `add` and `sub` forms.

Input from [`examples/scenario.json`](examples/scenario.json):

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

| Measurement | Result | Report field |
| --- | --- | --- |
| Core x0 value | `0` | `zero_register` |
| Unsupported or invalid instructions | `1` | `rejected` |
| Detected register dependencies | `[{"consumer": 2, "producer": 0, "register": "x1", "distance": 2}, {"consumer": 2, "producer": 1, "register": "x2", "distance": 1}]` | `engineering_analysis.raw_hazards` |

## Reproduce the simulation

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/riscv-instruction-simulator.git
cd riscv-instruction-simulator
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Explore a different input

Write a register and use it immediately in a supported arithmetic instruction; inspect the reported data dependency.

## Model assumptions and limits

This is not a complete RISC-V emulator, architecture compliance test or pipeline simulator.

## Algorithm verification

[`test_register_hazards.py`](test_register_hazards.py) checks the sample invariants, including:

```python
self.assertEqual(report['invalid'], 1)
self.assertEqual(len(report['raw_hazards']), 2)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_register_cpu.py
python test_instruction_trace.py
python test_server.py
python test_register_hazards.py
python test_client.py
python test_batch_runner.py
```

<details>
<summary>Interactive replay — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
