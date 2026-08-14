import { getInitData } from "./telegram";

export type AuthUser = {
  tg_user_id: number | null;
  username: string | null;
  phone: string | null;
};

export type AuthResult =
  | { ok: true; user: AuthUser }
  | { ok: false; status?: number; message: string };

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export function getApiBaseUrl(): string {
  return API_BASE_URL.replace(/\/$/, "");
}

export async function checkBackendReady(): Promise<AuthResult> {
  try {
    const response = await fetch(`${getApiBaseUrl()}/ready`);
    if (!response.ok) {
      return { ok: false, status: response.status, message: await response.text() };
    }
    return { ok: true, user: { tg_user_id: null, username: "ready", phone: null } };
  } catch (error) {
    return {
      ok: false,
      message: error instanceof Error ? error.message : "Backend is unreachable",
    };
  }
}

export async function authenticateTelegram(): Promise<AuthResult> {
  const initData = getInitData();

  if (!initData) {
    return {
      ok: false,
      message: "Mini App открыт вне Telegram или initData недоступен.",
    };
  }

  try {
    const response = await fetch(`${getApiBaseUrl()}/auth/telegram`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${initData}`,
      },
    });

    const text = await response.text();
    const payload = text ? JSON.parse(text) : null;

    if (!response.ok) {
      return {
        ok: false,
        status: response.status,
        message: payload?.detail ?? "Telegram auth failed",
      };
    }

    return { ok: true, user: payload };
  } catch (error) {
    return {
      ok: false,
      message: error instanceof Error ? error.message : "Telegram auth request failed",
    };
  }
}
