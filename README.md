# Shipment status tracker

`latest_statuses()` takes an iterable of `ScanEvent` records and returns a dictionary mapping each shipment ID to its latest status.

## Run the script

Use Python 3.9 or newer. The script uses only the Python standard library.

From the repository root, run this command to execute the built-in checks and print the sample result.

```powershell
python task-function.py
```

Expected output:

```text
{'S1': 'delivered', 'S2': 'picked_up'}
```

## Try your own scan events

Run `python -i task-function.py` from the repository root to execute the script and open a Python prompt with `ScanEvent` and `latest_statuses()` available. Enter the following at the prompt.

```python
events = [
    ScanEvent("e1", "S1", "picked_up", "2026-01-01 09:00"),
    ScanEvent("e2", "S1", "in_transit", "2026-01-01 11:00"),
]
print(latest_statuses(events))
```

This prints `{'S1': 'in_transit'}`. Each event takes an event ID, a shipment ID, a status (`picked_up`, `in_transit`, or `delivered`), and a UTC scan time in `YYYY-MM-DD HH:MM` format.
