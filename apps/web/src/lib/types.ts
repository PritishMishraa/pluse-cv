export type SignalQuality = "collecting" | "good" | "no_face" | "motion" | "low_light" | "decode_error";

export type RppgResult = {
  bpm: number | null;
  confidence: number;
  signalQuality: SignalQuality;
  samplesCollected: number;
  fps: number;
  waveform: number[];
  spectrum: { hz: number; power: number }[];
};
