from __future__ import annotations

import logging
from uuid import uuid4

from fastapi import WebSocket, WebSocketDisconnect

from rppg.frame_decode import decode_image, resize_for_processing
from rppg.pipeline import RppgPipeline

logger = logging.getLogger(__name__)


async def rppg_socket(websocket: WebSocket) -> None:
    await websocket.accept()
    connection_id = uuid4().hex[:8]
    client = f"{websocket.client.host}:{websocket.client.port}" if websocket.client else "unknown"
    logger.info("ws connected id=%s client=%s", connection_id, client)
    pipeline = RppgPipeline()
    frame_count = 0
    try:
        while True:
            payload = await websocket.receive_bytes()
            frame_count += 1
            logger.info(
                "ws frame received id=%s frame=%s bytes=%s",
                connection_id,
                frame_count,
                len(payload),
            )
            frame = decode_image(payload)
            if frame is None:
                result = {"bpm": None, "confidence": 0, "signalQuality": "decode_error"}
                logger.warning(
                    "ws frame decode_error id=%s frame=%s bytes=%s",
                    connection_id,
                    frame_count,
                    len(payload),
                )
                await websocket.send_json(result)
                continue

            result = pipeline.process_frame(resize_for_processing(frame))
            logger.info(
                "ws result sent id=%s frame=%s quality=%s bpm=%s confidence=%s "
                "samples=%s fps=%s waveform=%s spectrum=%s",
                connection_id,
                frame_count,
                result.get("signalQuality"),
                result.get("bpm"),
                result.get("confidence"),
                result.get("samplesCollected"),
                result.get("fps"),
                len(result.get("waveform", [])),
                len(result.get("spectrum", [])),
            )
            await websocket.send_json(result)
    except WebSocketDisconnect:
        logger.info("ws disconnected id=%s frames=%s", connection_id, frame_count)
    except Exception:
        logger.exception("ws error id=%s frames=%s", connection_id, frame_count)
        raise
    finally:
        pipeline.close()
