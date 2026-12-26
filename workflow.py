"""Execute a mnemonic instruction stream with per-instruction register diffs, track invalid instructions and present final nonzero integer register values."""
from app import CPU

def run(data):
    cpu = CPU()
    trace = []
    for pc, text in enumerate(data['instructions']):
        before = cpu.r.copy()
        try:
            cpu.execute(text)
            trace.append({'pc': pc * 4, 'instruction': text, 'delta': {f'x{i}': v for i, v in enumerate(cpu.r) if v != before[i]}, 'status': 'ok'})
        except (ValueError, IndexError) as exc:
            trace.append({'pc': pc * 4, 'instruction': text, 'status': 'rejected', 'reason': str(exc)})
    return {'trace': trace, 'registers': {f'x{i}': v for i, v in enumerate(cpu.r) if v}, 'rejected': sum((r['status'] == 'rejected' for r in trace)), 'zero_register': cpu.r[0]}
