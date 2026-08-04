"use client";

import { useRouter } from "next/navigation";
import { useRef, useState, type DragEvent, type FormEvent } from "react";

import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { useToast } from "@/context/ToastContext";
import { ApiError } from "@/lib/api-client";
import { meetingService } from "@/services/meeting.service";
import { cn } from "@/utils/cn";

const ACCEPTED_EXTENSIONS = [".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac", ".mp4", ".mov", ".webm", ".mkv", ".avi"];

export function UploadForm() {
  const router = useRouter();
  const { showToast } = useToast();
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [file, setFile] = useState<File | null>(null);
  const [title, setTitle] = useState("");
  const [isDragging, setIsDragging] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  function handleDrop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setIsDragging(false);
    const dropped = event.dataTransfer.files?.[0];
    if (dropped) setFile(dropped);
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!file) {
      showToast("Please choose a recording to upload.", "warning");
      return;
    }

    setIsSubmitting(true);
    try {
      const meeting = await meetingService.upload(file, title || undefined);
      showToast("Meeting uploaded successfully", "success");
      router.push(`/meetings/${meeting.id}`);
    } catch (error) {
      const message = error instanceof ApiError ? error.message : "Upload failed. Please try again.";
      showToast(message, "error");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-5">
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
          isDragging ? "border-amber-500 bg-amber-500/5" : "border-[var(--color-border)] hover:border-amber-500/50"
        )}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept={ACCEPTED_EXTENSIONS.join(",")}
          className="hidden"
          onChange={(e) => setFile(e.target.files?.[0] ?? null)}
        />
        {file ? (
          <>
            <p className="font-medium text-[var(--color-text)]">{file.name}</p>
            <p className="text-sm text-[var(--color-muted)]">{(file.size / (1024 * 1024)).toFixed(1)} MB &middot; click to change</p>
          </>
        ) : (
          <>
            <p className="font-medium text-[var(--color-text)]">Drop a recording here, or click to browse</p>
            <p className="text-sm text-[var(--color-muted)]">Audio or video &middot; up to 500MB</p>
          </>
        )}
      </div>

      <Input
        label="Meeting title (optional)"
        name="title"
        placeholder="Defaults to the file name"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
      />

      <Button type="submit" isLoading={isSubmitting}>
        {isSubmitting ? "Uploading..." : "Upload meeting"}
      </Button>
    </form>
  );
}
