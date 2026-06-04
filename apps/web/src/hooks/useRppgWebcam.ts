import { useCallback, useEffect, useRef, useState } from "react";
import type { RppgResult } from "../lib/types";

const WS_URL = import.meta.env.VITE_RPPG_WS_URL ?? "ws://localhost:8000/ws/rppg";

export function useRppgWebcam() {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const socketRef = useRef<WebSocket | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const intervalRef = useRef<number | null>(null);
  const [isRunning, setIsRunning] = useState(false);
  const [connection, setConnection] = useState<"idle" | "connecting" | "open" | "closed">("idle");
  const [result, setResult] = useState<RppgResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const captureFrame = useCallback(() => {
    const video = videoRef.current;
    const socket = socketRef.current;
    const canvas = canvasRef.current ?? document.createElement("canvas");
    canvasRef.current = canvas;

    if (!video || !socket || socket.readyState !== WebSocket.OPEN || video.videoWidth === 0) {
      return;
    }

    canvas.width = 320;
    canvas.height = Math.round((video.videoHeight / video.videoWidth) * canvas.width);
    const context = canvas.getContext("2d");
    if (!context) {
      return;
    }

    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    canvas.toBlob(
      (blob) => {
        if (blob && socket.readyState === WebSocket.OPEN) {
          socket.send(blob);
        }
      },
      "image/jpeg",
      0.72,
    );
  }, []);

  const stop = useCallback(() => {
    if (intervalRef.current) {
      window.clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
    socketRef.current?.close();
    socketRef.current = null;
    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;
    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }
    setIsRunning(false);
    setConnection("closed");
  }, []);

  const start = useCallback(async () => {
    setError(null);
    setConnection("connecting");

    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480, frameRate: { ideal: 30 } },
        audio: false,
      });
      streamRef.current = stream;

      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        await videoRef.current.play();
      }

      const socket = new WebSocket(WS_URL);
      socket.binaryType = "arraybuffer";
      socketRef.current = socket;

      socket.onopen = () => {
        setConnection("open");
        setIsRunning(true);
        intervalRef.current = window.setInterval(captureFrame, 100);
      };
      socket.onmessage = (event) => setResult(JSON.parse(event.data) as RppgResult);
      socket.onerror = () => setError("WebSocket connection failed");
      socket.onclose = () => setConnection("closed");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not start webcam");
      stop();
    }
  }, [captureFrame, stop]);

  useEffect(() => stop, [stop]);

  return {
    videoRef,
    result,
    isRunning,
    connection,
    error,
    start,
    stop,
  };
}
