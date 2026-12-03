# NetPulse - Python Backend Fundamentals

NetPulse is a FastAPI application for registering and monitoring network devices.

## Run

```bash
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs.

## Tests

```bash
python -m pytest -q
```

## Async demo

```bash
python -m examples.async_probe_demo
```

## In-memory behavior

NetPulse uses an in-memory repository. Devices and alerts are reset whenever the application restarts; no database or persistence is used.
