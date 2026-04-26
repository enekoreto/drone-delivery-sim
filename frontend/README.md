# Frontend

This is a static operator console for the simulator. It can be opened directly in a browser and points to the FastAPI orchestrator at `http://localhost:8000`.

## Run

Start the backend, then open:

```text
frontend/src/index.html
```

The console supports delivery request creation, mission start/cancel, latest telemetry polling, and request history.

If the API is running on another port, pass it with a query parameter:

```text
frontend/src/index.html?api=http://127.0.0.1:8001
```
