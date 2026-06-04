## Project: `pulse-cv`

A computer-vision rPPG system that estimates heart rate from ordinary webcam face video using OpenCV, MediaPipe, and signal processing.

```txt
Webcam/video → face ROI → rPPG signal extraction → HR estimate
```

## Scope

Build a **remote heart-rate estimator from face video**.

No gaze tracking.
No focus score.
No paid API.
No HRV / SpO₂ / BP claims.

Only:

```txt
Estimate heart rate from webcam video using facial color changes.
```

## References

[rPPG paper](./rouast2018.pdf)


## MVP pipeline

```txt
1. Capture webcam/video at ~30 FPS
2. Detect face landmarks
3. Select cheek / forehead ROI
4. Extract mean RGB values per frame
5. Build rolling 20–30s signal window
6. Detrend + normalize signal
7. Bandpass filter HR range
8. Run FFT
9. Pick dominant frequency
10. Convert to BPM
```

```txt
BPM = dominant_frequency_hz × 60
```

Use a feasible HR band:

```txt
0.7–4 Hz ≈ 42–240 BPM
```

## Algorithm v1

Start simple:

```txt
MediaPipe face landmarks
→ cheek ROI
→ mean green-channel intensity
→ detrend
→ bandpass 0.7–4 Hz
→ FFT
→ dominant peak
→ BPM
```

Green channel is a good first choice because it usually carries a stronger pulse signal than red or blue in rPPG.


## Confidence score

Base confidence on:

```txt
face detection consistency
ROI stability
enough frames collected
dominant FFT peak strength
BPM stability
lighting stability
motion level
```

UI disclaimer:

```txt
Experimental rPPG heart-rate estimate
Not for medical use
```

## Build order

### Phase 1: Offline video

```txt
video.mp4 → estimated BPM
```

Use this first because it is easier to debug.

### Phase 2: Live webcam

```txt
webcam → rolling BPM every 1s
```

### Phase 3: Dashboard

Show:

```txt
live BPM
signal waveform
frequency spectrum
confidence score
motion warning
lighting warning
```
