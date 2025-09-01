import type { Dataset, ChatResponse } from "./types"

const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000"
const API_KEY = import.meta.env.VITE_API_KEY || "change-me"

async function request<T>(path: string, opts: RequestInit = {}): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    ...opts,
    headers: {
      "X-API-Key": API_KEY,
      ...(opts.headers || {})
    }
  })
  if (!res.ok) {
    const txt = await res.text()
    throw new Error(`${res.status} ${res.statusText}: ${txt}`)
  }
  return res.json()
}

export async function listDatasets(): Promise<Dataset[]> {
  return request<Dataset[]>("/datasets")
}

export async function createDataset(name: string, file: File, description?: string): Promise<Dataset> {
  const form = new FormData()
  form.append("name", name)
  if (description) form.append("description", description)
  form.append("file", file)
  return request<Dataset>("/datasets", { method: "POST", body: form })
}

export async function chat(dataset_id: string, question: string, k = 5): Promise<ChatResponse> {
  return request<ChatResponse>("/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ dataset_id, question, k })
  })
}