/**
 * Thin API client for the Athlord backend.
 *
 * Types under `lib/generated/` are produced from the backend OpenAPI schema (derived from
 * `libs/athlord-contracts`) so the frontend and backend contracts never drift. The generator is
 * wired up alongside the API Gateway build in a later phase.
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8080";

/** Perform a typed GET request against the Athlord API. */
export async function apiGet<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: { Accept: "application/json", ...(init?.headers ?? {}) },
  });
  if (!response.ok) {
    throw new Error(`Athlord API ${response.status}: ${response.statusText}`);
  }
  return (await response.json()) as T;
}
