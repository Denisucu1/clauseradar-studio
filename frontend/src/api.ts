/** Clean, centralized HTTP client talking to our FastAPI "/api/..." routes. */
import type {
  AskContractResponse,
  AuthTokenResponse,
  CompareVersionsResponse,
  ContractDetail,
  ExportFairContractResponse,
  NegotiateClauseResponse,
  SampleContract,
  WhatIfSimulationResponse,
} from "./types";

async function requestJson<T>(url: string, options?: RequestInit): Promise<T> {
  const token = localStorage.getItem("clauseradar_token");
  const headers = new Headers(options?.headers);
  if (!(options?.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const res = await fetch(url, { ...options, headers });
  if (!res.ok) {
    const errBody = await res.json().catch(() => ({ detail: "Eroare de rețea" }));
    throw new Error(errBody.detail || `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getSamples: () => requestJson<SampleContract[]>("/api/contracts/samples"),

  analyzeSampleOrText: (payload: { sample_id?: string; title?: string; raw_text?: string; contract_type?: string }) =>
    requestJson<ContractDetail>("/api/contracts/analyze-text", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  uploadPdf: (file: File, contractType = "general") => {
    const form = new FormData();
    form.append("file", file);
    form.append("contract_type", contractType);
    return requestJson<ContractDetail>("/api/contracts/upload-pdf", {
      method: "POST",
      body: form,
    });
  },

  simulateWhatIf: (
    contractId: number,
    params: {
      exit_at_month: number;
      late_payment_days: number;
      missed_renewal_window: boolean;
      unannounced_exit: boolean;
    },
  ) =>
    requestJson<WhatIfSimulationResponse>(`/api/contracts/${contractId}/simulate`, {
      method: "POST",
      body: JSON.stringify(params),
    }),

  askQuestion: (contractId: number, question: string) =>
    requestJson<AskContractResponse>(`/api/contracts/${contractId}/ask`, {
      method: "POST",
      body: JSON.stringify({ question }),
    }),

  negotiateClause: (contractId: number, clauseId: number, preferredTone: "diplomatic" | "balanced" | "firm") =>
    requestJson<NegotiateClauseResponse>(`/api/contracts/${contractId}/clauses/${clauseId}/negotiate`, {
      method: "POST",
      body: JSON.stringify({ preferred_tone: preferredTone }),
    }),

  exportFairContract: (contractId: number) =>
    requestJson<ExportFairContractResponse>(`/api/contracts/${contractId}/export-fair`),

  getDemoDiffPair: () =>
    requestJson<{ title: string; version_a_text: string; version_b_text: string }>("/api/contracts/compare/demo-pair"),

  compareVersions: (payload: { use_demo_pair?: boolean; version_a_text?: string; version_b_text?: string }) =>
    requestJson<CompareVersionsResponse>("/api/contracts/compare", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  register: (email: string, full_name: string, password: string) =>
    requestJson<AuthTokenResponse>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, full_name, password }),
    }),

  login: (email: string, password: string) =>
    requestJson<AuthTokenResponse>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),
};
