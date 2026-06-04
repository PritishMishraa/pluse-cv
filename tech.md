Recommended stack:

```txt
frontend:   Vite + React + TypeScript
runtime:    Bun
backend:    FastAPI + WebSocket
python:     uv + Ruff
cv:         OpenCV + MediaPipe
signals:    NumPy + SciPy
charts:     Recharts
deploy:     Dockerized FastAPI on Fly.io / Railway + static frontend on Vercel
```

## Architecture

```txt
/apps/web
  Vite + React + TS
  Bun
  webcam capture
  live BPM UI
  waveform + FFT chart

/apps/api
  FastAPI
  uv
  Ruff
  OpenCV
  MediaPipe
  NumPy / SciPy
  WebSocket frame receiver
  rPPG pipeline

Dockerfile
docker-compose.yml
```

## Frontend

Use:

```txt
Vite + React + TypeScript
Bun
Tailwind
Recharts
```

Why:

Vite is a good fit because it ships with sensible defaults, a dev server, and optimized production builds without much config. ([vitejs][1])

Bun keeps the JS side simple because it gives you package install, script running, and a runtime in one tool. ([GitHub][2])

Frontend responsibilities:

```txt
1. access webcam using getUserMedia
2. render preview
3. sample frames at 15–30 FPS
4. downscale frames before sending
5. send JPEG/WebP frames over WebSocket
6. render live BPM, confidence, signal quality, waveform
```

Avoid frontend bloat:

```txt
No Next.js
No Redux
No tRPC
No heavy UI kit
No auth
No database in v1
```

Use local state only:

```txt
useState
useRef
useEffect
custom hooks
```

Suggested frontend packages:

```txt
@vitejs/plugin-react
typescript
tailwindcss
recharts
```

Maybe:

```txt
zustand
```

Only add Zustand if the UI state starts getting annoying.

## Backend

Use:

```txt
FastAPI
Uvicorn
OpenCV
MediaPipe
NumPy
SciPy
Pydantic Settings
```

FastAPI has first-class WebSocket support, where you define a `WebSocket` parameter and send/receive data over that connection. ([FastAPI][3])

Python tooling:

```txt
uv
ruff
pytest
```

uv is the right choice here because it handles Python project/package management and is built for speed. ([docs.astral.sh][4])

Ruff covers linting and formatting in one fast tool, so you can avoid the usual Black + isort + Flake8 pileup. ([docs.astral.sh][5])

Backend modules:

```txt
apps/api/src/rppg/
  __init__.py
  websocket.py
  frame_decode.py
  face_mesh.py
  roi.py
  signal_buffer.py
  filters.py
  bpm.py
  quality.py
```

Pipeline:

```txt
WebSocket frame
→ decode image
→ MediaPipe face landmarks
→ cheek/forehead ROI
→ mean RGB extraction
→ rolling signal buffer
→ detrend + normalize
→ bandpass filter
→ FFT
→ BPM + confidence
→ send result to frontend
```

## Real-time transport

Use **WebSocket**, not HTTP polling.

```txt
browser canvas frame
→ websocket binary frame
→ FastAPI receives bytes
→ returns JSON result
```

Message shape from backend:

```ts
type RppgResult = {
  bpm: number | null;
  confidence: number;
  signalQuality: "collecting" | "good" | "no_face" | "motion" | "low_light";
  samplesCollected: number;
  fps: number;
  waveform?: number[];
  spectrum?: { hz: number; power: number }[];
};
```

## Deployment strategy

### Best DX deployment

```txt
Frontend: Vercel
Backend: Fly.io or Railway
```

Why split them:

```txt
Vite frontend is static → Vercel is easy
FastAPI + OpenCV + MediaPipe needs native/system deps → Docker is safer
WebSocket backend should not be serverless
```

Use Docker for the backend. Fly.io supports deploying from a Dockerfile, and `fly launch` can detect and deploy it. ([Fly.io][6]) Railway also supports Dockerfiles when named `Dockerfile` at the root. ([Railway Docs][7])

My pick:

```txt
MVP: Railway
More serious/demo-stable: Fly.io
```

Railway is faster to set up. Fly.io gives you cleaner infra story and better control.

## Local dev

Root commands:

```txt
bun install
bun dev
uv sync
uv run fastapi dev apps/api/src/main.py
```

Better root scripts:

```json
{
  "scripts": {
    "dev": "concurrently \"bun --cwd apps/web dev\" \"uv run fastapi dev apps/api/src/main.py\"",
    "lint": "bun --cwd apps/web lint && uv run ruff check apps/api",
    "format": "uv run ruff format apps/api",
    "api": "uv run fastapi dev apps/api/src/main.py",
    "web": "bun --cwd apps/web dev"
  }
}
```

## Backend Dockerfile shape

Use this direction:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

COPY apps/api ./apps/api

CMD ["uv", "run", "uvicorn", "apps.api.src.main:app", "--host", "0.0.0.0", "--port", "8080"]
```

## Repo structure

```txt
pulse-cv/
  apps/
    web/
      src/
        components/
        hooks/
        lib/
        App.tsx
      package.json
      vite.config.ts

    api/
      src/
        main.py
        rppg/
          frame_decode.py
          landmarks.py
          roi.py
          signal_buffer.py
          filters.py
          bpm.py
          quality.py
          websocket.py
      pyproject.toml
      uv.lock

  Dockerfile
  docker-compose.yml
  package.json
  README.md
```

## Final stack decision

Use this:

```txt
Vite + React + TS
Bun
Tailwind
Recharts
FastAPI
WebSocket
uv
Ruff
OpenCV
MediaPipe
NumPy
SciPy
Docker
Vercel for frontend
Fly.io/Railway for backend
```

Do **not** add:

```txt
Next.js
database
auth
queues
Redis
Celery
Kubernetes
TurboRepo
GraphQL
Prisma
```

This keeps it sharp: one frontend, one Python CV backend, one real-time WebSocket loop, one Docker deploy.

[1]: https://vite.dev/guide/?utm_source=chatgpt.com "Getting Started"
[2]: https://github.com/oven-sh/bun?utm_source=chatgpt.com "oven-sh/bun: Incredibly fast JavaScript runtime, bundler ..."
[3]: https://fastapi.tiangolo.com/advanced/websockets/?utm_source=chatgpt.com "WebSockets"
[4]: https://docs.astral.sh/uv/?utm_source=chatgpt.com "uv"
[5]: https://docs.astral.sh/ruff/?utm_source=chatgpt.com "Ruff"
[6]: https://fly.io/docs/languages-and-frameworks/dockerfile/?utm_source=chatgpt.com "Deploy with a Dockerfile"
[7]: https://docs.railway.com/builds/dockerfiles?utm_source=chatgpt.com "Dockerfiles | Railway Docs"
