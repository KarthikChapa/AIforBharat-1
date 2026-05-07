/**
 * Authentication Store (Zustand)
 *
 * Manages user session state across the application.
 * Prototype: dummy auth, any credentials accepted.
 */

import { create } from "zustand";
import { persist } from "zustand/middleware";

export type UserRole = "public" | "operator" | "contractor";

export interface User {
  name: string;
  email: string;
  role: UserRole;
  department?: string;
  company?: string;
}

interface AuthState {
  isAuthenticated: boolean;
  role: UserRole;
  user: User | null;
  token: string | null;
  login: (role: "operator" | "contractor", email: string, password: string) => Promise<void>;
  logout: () => void;
}

// Demo user profiles
const DEMO_USERS: Record<string, User> = {
  operator: {
    name: "Priya Sharma",
    email: "officer@crpf.gov.in",
    role: "operator",
    department: "CRPF - Procurement Division",
  },
  contractor: {
    name: "Rajendra Kumar",
    email: "rajendra@constructions.co.in",
    role: "contractor",
    company: "Rajendra Construction Pvt. Ltd.",
  },
};

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      isAuthenticated: false,
      role: "public",
      user: null,
      token: null,

      login: async (role, email, _password) => {
        // Dummy auth - accept any credentials
        const demoUser = DEMO_USERS[role];
        const user: User = {
          ...demoUser,
          email: email || demoUser.email,
        };
        const token = `demo_${role}_${Date.now()}`;

        set({
          isAuthenticated: true,
          role,
          user,
          token,
        });
      },

      logout: () => {
        set({
          isAuthenticated: false,
          role: "public",
          user: null,
          token: null,
        });
      },
    }),
    {
      name: "tenderiq-auth",
    }
  )
);
