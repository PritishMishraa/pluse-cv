# Pulse CV

Remote photoplethysmography heart-rate estimation from ordinary face video.

This is an experimental rPPG application and is not for medical use.

## Stack

- Vite, React, TypeScript, Tailwind, Recharts
- FastAPI, WebSocket, OpenCV, MediaPipe, NumPy, SciPy
- Bun for frontend scripts
- uv and Ruff for Python tooling
- Docker for backend deployment

## Local Setup

```sh
bun install
uv sync --extra dev
```

## Run

```sh
bun dev
```

Frontend: `http://localhost:5173`

API: `http://localhost:8000`

## Deployment

Frontend is deployed on Vercel:

- Project: `pulse-cv`
- Production URL: `https://pulse-cv-beryl.vercel.app`
- Build command: `bun install && cd apps/web && bun run build`
- Output directory: `apps/web/dist`
- Production environment variable: `VITE_RPPG_WS_URL=wss://api-production-93d7.up.railway.app/ws/rppg`

Backend is deployed on Railway:

- Project: `pulse-cv-api`
- Service: `api`
- API URL: `https://api-production-93d7.up.railway.app`
- Health check: `https://api-production-93d7.up.railway.app/health`
- Production environment variable: `PULSE_CV_CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,https://pulse-cv-beryl.vercel.app,https://pulse-dhui0d8ja-pritishmishraas-projects.vercel.app`

## Offline Video

```sh
PYTHONPATH=apps/api/src uv run python -m rppg.offline video.mp4
```

The offline path runs:

```txt
video frame -> MediaPipe face mesh -> cheek ROI -> green signal -> detrend -> bandpass -> FFT -> BPM
```

## Live Webcam

The browser captures webcam frames, downscales them to JPEG, sends them over `/ws/rppg`, and renders:

- BPM
- confidence
- signal quality
- samples collected
- processing FPS
- waveform
- spectrum

## Docker

```sh
docker compose up --build
```

The container exposes the API on `http://localhost:8080`.
