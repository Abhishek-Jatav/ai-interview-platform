"use client";

import { useRouter } from "next/navigation";
import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

import { useToast } from "@/context/ToastContext";
import { ApiError } from "@/lib/api-client";
import { authService, type LoginInput, type RegisterInput } from "@/services/auth.service";
import type { User } from "@/types/api";

interface AuthContextValue {
  user: User | null;
  isLoading: boolean;
  login: (input: LoginInput) => Promise<void>;
  register: (input: RegisterInput) => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const router = useRouter();
  const { showToast } = useToast();

  useEffect(() => {
    authService
      .me()
      .then(setUser)
      .catch(() => setUser(null))
      .finally(() => setIsLoading(false));
  }, []);

  const login = useCallback(
    async (input: LoginInput) => {
      try {
        const loggedInUser = await authService.login(input);
        setUser(loggedInUser);
        showToast("Login successful", "success");
        router.push("/dashboard");
      } catch (error) {
        const message = error instanceof ApiError ? error.message : "Login failed. Please try again.";
        showToast(message, "error");
        throw error;
      }
    },
    [router, showToast]
  );

  const register = useCallback(
    async (input: RegisterInput) => {
      try {
        await authService.register(input);
        showToast("Account created. Please log in.", "success");
        router.push("/login");
      } catch (error) {
        const message = error instanceof ApiError ? error.message : "Registration failed. Please try again.";
        showToast(message, "error");
        throw error;
      }
    },
    [router, showToast]
  );

  const logout = useCallback(async () => {
    try {
      await authService.logout();
    } finally {
      setUser(null);
      showToast("You've been logged out", "info");
      router.push("/login");
    }
  }, [router, showToast]);

  const value = useMemo(
    () => ({ user, isLoading, login, register, logout }),
    [user, isLoading, login, register, logout]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
