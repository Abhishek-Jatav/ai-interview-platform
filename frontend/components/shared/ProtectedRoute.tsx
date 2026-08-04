"use client";

import { useRouter } from "next/navigation";
import { useEffect, type ReactNode } from "react";

import { Waveform } from "@/components/ui/Waveform";
import { useAuth } from "@/context/AuthContext";

export function ProtectedRoute({ children }: { children: ReactNode }) {
  const { user, isLoading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!isLoading && !user) {
      router.replace("/login");
    }
  }, [isLoading, user, router]);

  if (isLoading || !user) {
    return (
      <div className="flex min-h-[50vh] items-center justify-center">
        <Waveform label="Loading your workspace..." />
      </div>
    );
  }

  return <>{children}</>;
}
