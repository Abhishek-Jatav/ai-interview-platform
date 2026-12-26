"use client";

import { useEffect, useRef, useState, type PointerEvent } from "react";

import { Button } from "@/components/ui/Button";

type Box = { x: number; y: number; w: number; h: number }; // values from 0 to 1
type Stage = "idle" | "preview" | "recording";

// change this in the .env file, not here
const MAX_MINUTES = Number(process.env.NEXT_PUBLIC_MAX_RECORDING_MINUTES) || 1;

// a timer inside a worker keeps running when you switch to the meeting tab
function createTicker(onTick: () => void) {
  const url = URL.createObjectURL(
    new Blob(["setInterval(() => postMessage(0), 66)"]),
  );
  const worker = new Worker(url);
  URL.revokeObjectURL(url);
  worker.onmessage = onTick;
  return worker;
}

export function LiveRecorder({
  onRecorded,
}: {
  onRecorded: (file: File) => void;
}) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const streamsRef = useRef<MediaStream[]>([]);
  const recorderRef = useRef<MediaRecorder | null>(null);
  const workerRef = useRef<Worker | null>(null);
  const audioRef = useRef<AudioContext | null>(null);
  const dragStart = useRef<{ x: number; y: number } | null>(null);

  const [stage, setStage] = useState<Stage>("idle");
  const [box, setBox] = useState<Box | null>(null);
  const [seconds, setSeconds] = useState(0);
  const [message, setMessage] = useState("");

  function cleanUp() {
    workerRef.current?.terminate();
    streamsRef.current.forEach((stream) =>
      stream.getTracks().forEach((track) => track.stop()),
    );
    streamsRef.current = [];
    audioRef.current?.close();
    audioRef.current = null;
  }

  // stop everything if the user leaves the page
  useEffect(() => () => cleanUp(), []);

  useEffect(() => {
    if (stage !== "recording") return;
    const startedAt = Date.now();
    // the worker timer stays accurate even when this tab is in the background
    const ticker = createTicker(() => {
      const passed = Math.floor((Date.now() - startedAt) / 1000);
      setSeconds(Math.min(passed, MAX_MINUTES * 60));
      if (passed >= MAX_MINUTES * 60) finish(); // auto Done
    });
    return () => ticker.terminate();
  }, [stage]);

  async function chooseScreen() {
    setMessage("");
    try {
      const screen = await navigator.mediaDevices.getDisplayMedia({
        video: true,
        audio: true,
      });
      streamsRef.current = [screen];
      try {
        streamsRef.current.push(
          await navigator.mediaDevices.getUserMedia({ audio: true }),
        );
      } catch {
        setMessage(
          "Microphone is blocked, so your own voice will not be recorded.",
        );
      }
      // the browser's "Stop sharing" button
      screen.getVideoTracks()[0]!.onended = () => {
        if (recorderRef.current?.state === "recording") finish();
        else cancel();
      };
      setBox(null);
      setStage("preview");
      if (videoRef.current) {
        videoRef.current.srcObject = screen;
        await videoRef.current.play();
      }
    } catch {
      setMessage(
        "Screen sharing was cancelled or is not supported. Use Chrome or Edge on a computer.",
      );
    }
  }

  function point(event: PointerEvent<HTMLDivElement>) {
    const rect = event.currentTarget.getBoundingClientRect();
    const clamp = (n: number) => Math.min(1, Math.max(0, n));
    return {
      x: clamp((event.clientX - rect.left) / rect.width),
      y: clamp((event.clientY - rect.top) / rect.height),
    };
  }

  function startDrag(event: PointerEvent<HTMLDivElement>) {
    if (stage !== "preview") return;
    event.currentTarget.setPointerCapture(event.pointerId);
    dragStart.current = point(event);
    setBox(null);
  }

  function moveDrag(event: PointerEvent<HTMLDivElement>) {
    const start = dragStart.current;
    if (!start) return;
    const now = point(event);
    setBox({
      x: Math.min(start.x, now.x),
      y: Math.min(start.y, now.y),
      w: Math.abs(now.x - start.x),
      h: Math.abs(now.y - start.y),
    });
  }

  function croppedVideoTrack(video: HTMLVideoElement, area: Box) {
    const canvas = document.createElement("canvas");
    canvas.width = Math.floor((area.w * video.videoWidth) / 2) * 2;
    canvas.height = Math.floor((area.h * video.videoHeight) / 2) * 2;
    const context = canvas.getContext("2d")!;
    const draw = () =>
      context.drawImage(
        video,
        area.x * video.videoWidth,
        area.y * video.videoHeight,
        area.w * video.videoWidth,
        area.h * video.videoHeight,
        0,
        0,
        canvas.width,
        canvas.height,
      );
    draw();
    workerRef.current = createTicker(draw);
    const stream = canvas.captureStream(15);
    streamsRef.current.push(stream);
    return stream.getVideoTracks()[0]!;
  }

  function start() {
    const video = videoRef.current;
    const [screen, mic] = streamsRef.current;
    if (!video || !screen) return;

    // join meeting sound and microphone into one audio track
    const sources = [screen, mic].filter(
      (stream) => stream && stream.getAudioTracks().length > 0,
    );
    if (sources.length === 0) {
      setMessage(
        "No sound found. Allow the microphone, or share a tab with 'Share tab audio' on.",
      );
      return;
    }
    const audio = new AudioContext();
    audioRef.current = audio;
    const mixed = audio.createMediaStreamDestination();
    sources.forEach((stream) =>
      audio.createMediaStreamSource(stream!).connect(mixed),
    );

    // a very small box is treated as an accidental click
    const useCrop = box && box.w > 0.05 && box.h > 0.05;
    const videoTrack = useCrop
      ? croppedVideoTrack(video, box)
      : screen.getVideoTracks()[0]!;

    const chunks: Blob[] = [];
    const recorder = new MediaRecorder(
      new MediaStream([videoTrack, ...mixed.stream.getAudioTracks()]),
      {
        mimeType: "video/webm",
        videoBitsPerSecond: 1_000_000,
      },
    );
    recorder.ondataavailable = (event) => chunks.push(event.data);
    recorder.onstop = () => {
      const stamp = new Date().toISOString().slice(0, 16).replace(/[:T]/g, "-");
      onRecorded(
        new File(chunks, `meeting-${stamp}.webm`, { type: "video/webm" }),
      );
      cleanUp();
      setStage("idle");
      setMessage("Recording added below. Add a title and press Upload.");
    };
    recorder.start(1000);
    recorderRef.current = recorder;
    setSeconds(0);
    setMessage("");
    setStage("recording");
  }

  function finish() {
    if (recorderRef.current?.state === "recording") recorderRef.current.stop();
  }

  function cancel() {
    cleanUp();
    setStage("idle");
    setBox(null);
  }

  const time = `${String(Math.floor(seconds / 60)).padStart(2, "0")}:${String(seconds % 60).padStart(2, "0")}`;

  return (
    <div className={`flex flex-col justify-center gap-3 rounded-card border-2 border-dashed border-[var(--color-border)] p-6 ${stage === "idle" ? "text-center" : "md:col-span-2"}`}>
      {stage === "idle" ? (
        <Button type="button" onClick={chooseScreen}>
          Record live meeting
        </Button>
      ) : null}

      {stage === "preview" ? (
        <p className="text-sm text-[var(--color-muted)]">
          Drag on the preview to select the area to record. Skip this to record
          everything.
        </p>
      ) : null}
      {stage === "recording" ? (
        <p className="text-sm text-rose-500">Recording {time} (max {MAX_MINUTES} min)</p>
      ) : null}

      <div className={stage === "idle" ? "hidden" : "block"}>
        <div
          className="relative cursor-crosshair touch-none select-none overflow-hidden"
          onPointerDown={startDrag}
          onPointerMove={moveDrag}
          onPointerUp={() => (dragStart.current = null)}>
          <video ref={videoRef} muted playsInline className="block w-full" />
          {box ? (
            <div
              className="pointer-events-none absolute border-2 border-amber-500"
              style={{
                left: `${box.x * 100}%`,
                top: `${box.y * 100}%`,
                width: `${box.w * 100}%`,
                height: `${box.h * 100}%`,
              }}
            />
          ) : null}
        </div>
      </div>

      {stage === "preview" ? (
        <div className="flex gap-3">
          <Button type="button" onClick={start}>
            Start recording
          </Button>
          <Button type="button" onClick={() => setBox(null)}>
            Reset area
          </Button>
          <Button type="button" onClick={cancel}>
            Cancel
          </Button>
        </div>
      ) : null}
      {stage === "recording" ? (
        <Button type="button" onClick={finish}>
          Done
        </Button>
      ) : null}

      {message ? (
        <p className="text-sm text-[var(--color-muted)]">{message}</p>
      ) : null}
    </div>
  );
}
