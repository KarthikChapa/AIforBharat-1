/**
 * API Client for TenderIQ Backend
 *
 * Centralized HTTP client with auth token injection,
 * error handling, and typed responses.
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

interface ApiOptions {
  method?: "GET" | "POST" | "PUT" | "DELETE";
  body?: unknown;
  token?: string | null;
}

interface ApiError {
  status: string;
  code: string;
  message: string;
  details?: Record<string, unknown>;
}

export class ApiClientError extends Error {
  status: number;
  code: string;
  details?: Record<string, unknown>;

  constructor(status: number, error: ApiError) {
    super(error.message);
    this.status = status;
    this.code = error.code;
    this.details = error.details;
  }
}

export async function apiClient<T>(endpoint: string, options: ApiOptions = {}): Promise<T> {
  const { method = "GET", body, token } = options;

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE}${endpoint}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({
      status: "error",
      code: "UNKNOWN",
      message: `Request failed with status ${response.status}`,
    }));
    throw new ApiClientError(response.status, error);
  }

  return response.json();
}

// ─── Typed API Functions ────────────────────────────────────────────────────

// Auth
export const authApi = {
  login: (email: string, password: string, role: string) =>
    apiClient<{ token: string; role: string; user: Record<string, string> }>("/auth/login", {
      method: "POST",
      body: { email, password, role },
    }),

  me: (token: string) =>
    apiClient<{ name: string; email: string; role: string }>("/auth/me", { token }),

  logout: (token: string) =>
    apiClient("/auth/logout", { method: "POST", token }),
};

// Public
export const publicApi = {
  getTenders: () => apiClient<Array<Record<string, unknown>>>("/public/tenders"),
  getTenderDetail: (id: string) => apiClient<Record<string, unknown>>(`/public/tenders/${id}`),
  getAwards: () => apiClient<Array<Record<string, unknown>>>("/public/awards"),
  getStats: () =>
    apiClient<{
      total_tenders: number;
      total_bidders_evaluated: number;
      avg_processing_time_hours: number;
      digital_adoption_rate: number;
    }>("/public/stats"),
};

// Operator
export const operatorApi = {
  getTenders: (token: string) =>
    apiClient<Array<Record<string, unknown>>>("/tenders", { token }),

  createTender: (token: string, data: { name: string; department?: string; estimated_cost?: number }) =>
    apiClient("/tenders", { method: "POST", body: data, token }),

  getEvaluations: (token: string) =>
    apiClient<Array<Record<string, unknown>>>("/evaluations", { token }),

  triggerEvaluation: (token: string, tenderId: string) =>
    apiClient("/evaluations", { method: "POST", body: { tender_id: tenderId }, token }),

  getReviews: (token: string) =>
    apiClient<Array<Record<string, unknown>>>("/reviews", { token }),

  submitReview: (token: string, reviewId: string, decision: string) =>
    apiClient(`/reviews/${reviewId}`, { method: "PUT", body: { decision }, token }),

  getAuditTrail: (token: string) =>
    apiClient<Array<Record<string, unknown>>>("/audit", { token }),
};

// Contractor
export const contractorApi = {
  getAvailableTenders: (token: string) =>
    apiClient<Array<Record<string, unknown>>>("/contractor/tenders", { token }),

  submitBid: (token: string, tenderId: string, documents: string[]) =>
    apiClient("/contractor/submissions", {
      method: "POST",
      body: { tender_id: tenderId, documents },
      token,
    }),

  getSubmissions: (token: string) =>
    apiClient<Array<Record<string, unknown>>>("/contractor/submissions", { token }),

  getPerformance: (token: string) =>
    apiClient<Record<string, unknown>>("/contractor/performance", { token }),

  getNotifications: (token: string) =>
    apiClient<Array<Record<string, unknown>>>("/contractor/notifications", { token }),
};
