from __future__ import annotations

import argparse

import cv2

from rppg.pipeline import RppgPipeline


def estimate_video(path: str) -> dict:
    capture = cv2.VideoCapture(path)
    if not capture.isOpened():
        raise RuntimeError(f"Could not open video: {path}")

    fps = capture.get(cv2.CAP_PROP_FPS) or 30.0
    pipeline = RppgPipeline()
    result: dict = {}
    frame_index = 0

    try:
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            result = pipeline.process_frame(frame, timestamp=frame_index / fps)
            frame_index += 1
    finally:
        capture.release()
        pipeline.close()

    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Estimate heart rate from a face video.")
    parser.add_argument("video", help="Path to an input video file")
    args = parser.parse_args()
    result = estimate_video(args.video)
    print(result)


if __name__ == "__main__":
    main()
