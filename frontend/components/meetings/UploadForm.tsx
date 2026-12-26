"use client";

import { useRouter } from "next/navigation";
import { useRef, useState, type DragEvent, type FormEvent } from "react";

import { LiveRecorder } from "@/components/meetings/LiveRecorder";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { useToast } from "@/context/ToastContext";
import { meetingService } from "@/services/meeting.service";
import { cn } from "@/utils/cn";
import type { Meeting } from "@/types/api";

const ACCEPTED_EXTENSIONS = [".mp3", ".wav", ".m4a", ".mp4", ".mov", ".webm"];

// fetch can't report upload progress, so we use XMLHttpRequest
function uploadWithProgress(
  file: File,
  title: string,
  onProgress: (percent: number) => void,
) {
  return new Promise<Meeting>((resolve, reject) => {
    const data = new FormData();
    data.append("file", file);
    if (title) data.append("title", title);

    const xhr = new XMLHttpRequest();
    xhr.open("POST", "/api/meetings");
    xhr.upload.onprogress = (e) => {
      if (e.lengthComputable)
        onProgress(Math.round((e.loaded / e.total) * 100));
    };
    xhr.onload = () => {
      let body;
      try {
        body = JSON.parse(xhr.responseText);
      } catch {
        body = null;
      }
      if (xhr.status === 201 && body) resolve(body as Meeting);
      else
        reject(
          new Error(
            body?.error?.message ?? `Upload failed (error ${xhr.status}).`,
          ),
        );
    };
    xhr.onerror = () =>
      reject(new Error("Network error. Please check your connection."));
    xhr.send(data);
  });
}

// same limit as live recording, set in the .env file
const MAX_MINUTES = Number(process.env.NEXT_PUBLIC_MAX_RECORDING_MINUTES) || 1;

// reads the length (in seconds) of an audio or video file
function getDuration(file: File) {
  return new Promise<number>((resolve, reject) => {
    const media = document.createElement("video");
    const url = URL.createObjectURL(file);
    const done = () => {
      if (!Number.isFinite(media.duration)) return;
      URL.revokeObjectURL(url);
      resolve(media.duration);
    };
    media.preload = "metadata";
    media.onloadedmetadata = () => {
      // some recordings don't store their length, jumping to the end finds it
      if (!Number.isFinite(media.duration)) media.currentTime = 1e10;
      done();
    };
    media.ondurationchange = done;
    media.onerror = () => {
      URL.revokeObjectURL(url);
      reject(new Error("unreadable"));
    };
    media.src = url;
  });
}

export function UploadForm() {
  const router = useRouter();
  const { showToast } = useToast();
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [file, setFile] = useState<File | null>(null);
  const [title, setTitle] = useState("");
  const [isDragging, setIsDragging] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [progress, setProgress] = useState(0);
  const [errorMessage, setErrorMessage] = useState("");

  async function pickFile(picked: File) {
    setFile(null);
    setErrorMessage("");
    try {
      // 2 extra seconds, so a 1:00 file is not rejected
      if ((await getDuration(picked)) > MAX_MINUTES * 60 + 2) {
        setErrorMessage(`This file is too long. The limit is ${MAX_MINUTES} minute(s).`);
        return;
      }
      setFile(picked);
    } catch {
      setErrorMessage("Could not read this file's length. Please try an mp4, webm or mp3 file.");
    }
  }

  function handleDrop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setIsDragging(false);
    const dropped = event.dataTransfer.files?.[0];
    if (dropped) pickFile(dropped);
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!file) {
      showToast("Please choose a recording to upload.", "warning");
      return;
    }

    setIsSubmitting(true);
    setProgress(0);
    setErrorMessage("");
    try {
      // refreshes an expired login before sending a big file
      await meetingService.list({ limit: 1 });
      const meeting = await uploadWithProgress(file, title, setProgress);
      showToast("Meeting uploaded successfully", "success");
      router.push(`/meetings/${meeting.id}`);
    } catch (error) {
      const message =
        error instanceof Error
          ? error.message
          : "Upload failed. Please try again.";
      setErrorMessage(message);
      showToast(message, "error");
      setIsSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-5">
      <div className="grid gap-4 md:grid-cols-2">
      <LiveRecorder onRecorded={setFile} />

      <div
        onDragOver={(e) => {
          e.preventDefault();
          setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        className={cn(
          "flex cursor-pointer flex-col items-center justify-center gap-2 rounded-card border-2 border-dashed p-10 text-center transition-colors",
          isDragging
            ? "border-amber-500 bg-amber-500/5"
            : "border-[var(--color-border)] hover:border-amber-500/50",
        )}>
        <input
          ref={fileInputRef}
          type="file"
          accept={ACCEPTED_EXTENSIONS.join(",")}
          className="hidden"
          onChange={(e) => {
            const picked = e.target.files?.[0];
            if (picked) pickFile(picked);
            e.target.value = "";
          }}
        />
        {file ? (
          <>
            <p className="font-medium text-[var(--color-text)]">{file.name}</p>
            <p className="text-sm text-[var(--color-muted)]">
              {(file.size / (1024 * 1024)).toFixed(1)} MB &middot; click to
              change
            </p>
          </>
        ) : (
          <>
            <p className="font-medium text-[var(--color-text)]">
              Drop a recording here, or click to browse
            </p>
            <p className="text-sm text-[var(--color-muted)]">
              Audio or video &middot; max {MAX_MINUTES} min
            </p>
          </>
        )}
      </div>
      </div>

      <Input
        label="Meeting title (optional)"
        name="title"
        placeholder="Defaults to the file name"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
      />

      {isSubmitting ? (
        <div>
          <progress value={progress} max={100} className="w-full" />
          <p className="text-sm text-[var(--color-muted)]">
            {progress < 100
              ? `Uploading: ${progress}%`
              : "Saving your file, please wait..."}
          </p>
        </div>
      ) : null}
      {errorMessage ? (
        <p className="text-sm text-rose-500">{errorMessage}</p>
      ) : null}

      <Button type="submit" isLoading={isSubmitting}>
        {isSubmitting ? "Uploading..." : "Upload meeting"}
      </Button>
    </form>
  );
}
