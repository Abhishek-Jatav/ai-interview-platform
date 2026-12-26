import { UploadForm } from "@/components/meetings/UploadForm";
import { Card } from "@/components/ui/Card";

export default function UploadMeetingPage() {
  return (
    <div className="mx-auto max-w-4xl">
      <div className="mb-6">
        <h1 className="font-display text-2xl font-semibold text-[var(--color-text)]">Upload a meeting</h1>
        <p className="mt-1 text-sm text-[var(--color-muted)]">
          We&apos;ll transcribe it, summarize it, and pull out action items and decisions automatically.
        </p>
      </div>
      <Card>
        <UploadForm />
      </Card>
    </div>
  );
}
