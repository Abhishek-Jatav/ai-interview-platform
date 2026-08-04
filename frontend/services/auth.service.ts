import { apiFetch } from "@/lib/api-client";
import type { User } from "@/types/api";

export interface RegisterInput {
  name: string;
  email: string;
  password: string;
}

export interface LoginInput {
  email: string;
  password: string;
}

export const authService = {
  register(input: RegisterInput) {
    return apiFetch<User>("/api/auth/register", { method: "POST", body: input });
  },

  login(input: LoginInput) {
    return apiFetch<User>("/api/auth/login", { method: "POST", body: input });
  },

  logout() {
    return apiFetch<{ success: boolean }>("/api/auth/logout", { method: "POST" });
  },

  me() {
    return apiFetch<User>("/api/auth/me");
  },
};
