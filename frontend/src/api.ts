import { getInitData } from "./telegram";

export type AuthUser = {
  tg_user_id: number | null;
  username: string | null;
  phone: string | null;
};

export type ProductMacros = {
  fat: string;
  carbs: string;
  protein: string;
  kcal: string;
};

export type Product = {
  id: number;
  name: string;
  description: string;
  price: number;
  ingredients: string;
  image_url: string | null;
  image?: string | null;
  weight: string;
  macros: ProductMacros | null;
  category_id?: number | null;
  category_title?: string | null;
  category?: {
    id: number;
    title: string;
  } | null;
};

export type CartItem = {
  product_id: number;
  amount: number;
};

export type Cart = {
  id: number;
  user_id: number;
  items: CartItem[];
};

export type OrderItem = {
  order_id: number;
  product_id: number | null;
  unit_price: number;
  product_name: string;
  amount: number;
};

export type PaymentMethod = "cash" | "bank_transfer";

export type Order = {
  id: number;
  order_number: string;
  total_price: number;
  status: string;
  payment_method: PaymentMethod;
  updated_at?: string | null;
  customer_phone: string;
  address: string;
  comment: string | null;
  items: OrderItem[];
};

export type CreateOrderPayload = {
  customer_phone: string;
  address: string;
  payment_method: PaymentMethod;
  comment?: string | null;
};

export type AuthResult =
  | { ok: true; user: AuthUser }
  | { ok: false; status?: number; message: string };

export type ApiResult<T> = { ok: true; data: T } | { ok: false; status?: number; message: string };

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";
const PRODUCT_IMAGES_BASE_URL = import.meta.env.VITE_PRODUCT_IMAGES_BASE_URL ?? "";

export function getApiBaseUrl(): string {
  return API_BASE_URL.replace(/\/$/, "");
}

export function getPaymentQrUrl(version?: string | number): string {
  const suffix = version ? `?v=${encodeURIComponent(String(version))}` : "";
  return `/static/payment_qr.jpg${suffix}`;
}

function encodePath(path: string): string {
  return path.split("/").map(encodeURIComponent).join("/");
}

function joinUrl(baseUrl: string, path: string): string {
  return `${baseUrl.replace(/\/$/, "")}/${encodePath(path.replace(/^\/+/, ""))}`;
}

export function getProductImageUrl(imageUrl: string | null): string | null {
  if (!imageUrl) {
    return null;
  }

  if (/^https?:\/\//i.test(imageUrl)) {
    return imageUrl;
  }

  if (!PRODUCT_IMAGES_BASE_URL) {
    return null;
  }

  return joinUrl(PRODUCT_IMAGES_BASE_URL, imageUrl);
}

function getImageMimeType(imageUrl: string | null): string {
  const path = imageUrl?.split("?")[0].toLowerCase() ?? "";

  if (path.endsWith(".png")) {
    return "image/png";
  }

  if (path.endsWith(".jpg") || path.endsWith(".jpeg")) {
    return "image/jpeg";
  }

  if (path.endsWith(".gif")) {
    return "image/gif";
  }

  if (path.endsWith(".svg")) {
    return "image/svg+xml";
  }

  return "image/webp";
}

export function getProductImageSrc(product: Product): string | null {
  const imageUrl = getProductImageUrl(product.image_url);

  if (imageUrl) {
    return imageUrl;
  }

  if (product.image) {
    if (product.image.startsWith("data:")) {
      return product.image;
    }

    return `data:${getImageMimeType(product.image_url)};base64,${product.image}`;
  }

  return getProductImageUrl(product.image_url);
}

async function parseResponse(response: Response): Promise<unknown> {
  const text = await response.text();

  if (!text) {
    return null;
  }

  try {
    return JSON.parse(text);
  } catch {
    return text;
  }
}

function getErrorMessage(payload: unknown, fallback: string): string {
  if (payload && typeof payload === "object" && "detail" in payload) {
    const detail = (payload as { detail?: unknown }).detail;

    if (Array.isArray(detail)) {
      const phoneError = detail.find((item) => {
        if (!item || typeof item !== "object" || !("loc" in item)) {
          return false;
        }

        const loc = (item as { loc?: unknown }).loc;
        return Array.isArray(loc) && loc.includes("customer_phone");
      });

      if (phoneError) {
        return "Укажите российский номер телефона в форматах: +7 999 123-45-67, 8 999 123-45-67 или 9991234567.";
      }

      const messages = detail
        .map((item) => {
          if (!item || typeof item !== "object" || !("msg" in item)) {
            return null;
          }

          const message = (item as { msg?: unknown }).msg;
          return typeof message === "string" ? message : null;
        })
        .filter((message): message is string => Boolean(message));

      return messages.length ? messages.join(". ") : fallback;
    }

    return typeof detail === "string" ? detail : fallback;
  }

  return fallback;
}

function getAuthHeaders(): HeadersInit | null {
  const initData = getInitData();

  if (!initData) {
    return null;
  }

  return {
    Authorization: `Bearer ${initData}`,
  };
}

export async function checkBackendReady(): Promise<AuthResult> {
  try {
    const response = await fetch("/ready");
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

    const payload = await parseResponse(response);

    if (!response.ok) {
      return {
        ok: false,
        status: response.status,
        message: getErrorMessage(payload, "Telegram auth failed"),
      };
    }

    return { ok: true, user: payload as AuthUser };
  } catch (error) {
    return {
      ok: false,
      message: error instanceof Error ? error.message : "Telegram auth request failed",
    };
  }
}

export async function getProducts(): Promise<ApiResult<Product[]>> {
  try {
    const response = await fetch(`${getApiBaseUrl()}/products/`);
    const payload = await parseResponse(response);

    if (!response.ok) {
      return {
        ok: false,
        status: response.status,
        message: getErrorMessage(payload, "Не удалось загрузить меню"),
      };
    }

    return { ok: true, data: payload as Product[] };
  } catch (error) {
    return {
      ok: false,
      message: error instanceof Error ? error.message : "Меню недоступно",
    };
  }
}

export async function getCart(): Promise<ApiResult<Cart | null>> {
  const headers = getAuthHeaders();

  if (!headers) {
    return {
      ok: false,
      message: "Mini App открыт вне Telegram или initData недоступен.",
    };
  }

  try {
    const response = await fetch(`${getApiBaseUrl()}/cart`, { headers });
    const payload = await parseResponse(response);

    if (response.status === 404) {
      return { ok: true, data: null };
    }

    if (!response.ok) {
      return {
        ok: false,
        status: response.status,
        message: getErrorMessage(payload, "Не удалось загрузить корзину"),
      };
    }

    return { ok: true, data: payload as Cart };
  } catch (error) {
    return {
      ok: false,
      message: error instanceof Error ? error.message : "Корзина недоступна",
    };
  }
}

export async function addCartItem(productId: number, amount = 1): Promise<ApiResult<Cart>> {
  const headers = getAuthHeaders();

  if (!headers) {
    return {
      ok: false,
      message: "Mini App открыт вне Telegram или initData недоступен.",
    };
  }

  try {
    const response = await fetch(`${getApiBaseUrl()}/cart/items/`, {
      method: "POST",
      headers: {
        ...headers,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        product_id: productId,
        amount,
      }),
    });
    const payload = await parseResponse(response);

    if (!response.ok) {
      return {
        ok: false,
        status: response.status,
        message: getErrorMessage(payload, "Не удалось добавить товар"),
      };
    }

    return { ok: true, data: payload as Cart };
  } catch (error) {
    return {
      ok: false,
      message: error instanceof Error ? error.message : "Не удалось добавить товар",
    };
  }
}

export async function deleteCartItem(productId: number, amount = 1): Promise<ApiResult<Cart>> {
  const headers = getAuthHeaders();

  if (!headers) {
    return {
      ok: false,
      message: "Mini App открыт вне Telegram или initData недоступен.",
    };
  }

  try {
    const response = await fetch(`${getApiBaseUrl()}/cart/items/`, {
      method: "DELETE",
      headers: {
        ...headers,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        product_id: productId,
        amount,
      }),
    });
    const payload = await parseResponse(response);

    if (!response.ok) {
      return {
        ok: false,
        status: response.status,
        message: getErrorMessage(payload, "Не удалось удалить товар"),
      };
    }

    return { ok: true, data: payload as Cart };
  } catch (error) {
    return {
      ok: false,
      message: error instanceof Error ? error.message : "Не удалось удалить товар",
    };
  }
}

export async function createOrder(payload: CreateOrderPayload): Promise<ApiResult<Order>> {
  const headers = getAuthHeaders();

  if (!headers) {
    return {
      ok: false,
      message: "Mini App открыт вне Telegram или initData недоступен.",
    };
  }

  try {
    const response = await fetch(`${getApiBaseUrl()}/orders`, {
      method: "POST",
      headers: {
        ...headers,
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });
    const responsePayload = await parseResponse(response);

    if (!response.ok) {
      return {
        ok: false,
        status: response.status,
        message: getErrorMessage(responsePayload, "Не удалось оформить заказ"),
      };
    }

    return { ok: true, data: responsePayload as Order };
  } catch (error) {
    return {
      ok: false,
      message: error instanceof Error ? error.message : "Не удалось оформить заказ",
    };
  }
}

export async function getOrder(orderId: number): Promise<ApiResult<Order>> {
  const headers = getAuthHeaders();

  if (!headers) {
    return {
      ok: false,
      message: "Mini App открыт вне Telegram или initData недоступен.",
    };
  }

  try {
    const response = await fetch(`${getApiBaseUrl()}/orders/${orderId}`, { headers });
    const payload = await parseResponse(response);

    if (!response.ok) {
      return {
        ok: false,
        status: response.status,
        message: getErrorMessage(payload, "Не удалось обновить статус заказа"),
      };
    }

    return { ok: true, data: payload as Order };
  } catch (error) {
    return {
      ok: false,
      message: error instanceof Error ? error.message : "Не удалось обновить статус заказа",
    };
  }
}

export async function setOrderPaymentMethod(orderId: number, paymentMethod: PaymentMethod): Promise<ApiResult<Order>> {
  const headers = getAuthHeaders();

  if (!headers) {
    return {
      ok: false,
      message: "Mini App открыт вне Telegram или initData недоступен.",
    };
  }

  try {
    const response = await fetch(`${getApiBaseUrl()}/orders/${orderId}/payment-method`, {
      method: "PATCH",
      headers: {
        ...headers,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        payment_method: paymentMethod,
      }),
    });
    const payload = await parseResponse(response);

    if (!response.ok) {
      return {
        ok: false,
        status: response.status,
        message: getErrorMessage(payload, "Не удалось изменить способ оплаты"),
      };
    }

    return { ok: true, data: payload as Order };
  } catch (error) {
    return {
      ok: false,
      message: error instanceof Error ? error.message : "Не удалось изменить способ оплаты",
    };
  }
}

export async function cancelOrder(orderId: number): Promise<ApiResult<null>> {
  const headers = getAuthHeaders();

  if (!headers) {
    return {
      ok: false,
      message: "Mini App открыт вне Telegram или initData недоступен.",
    };
  }

  try {
    const response = await fetch(`${getApiBaseUrl()}/orders/${orderId}/delete`, {
      method: "DELETE",
      headers,
    });
    const payload = await parseResponse(response);

    if (!response.ok) {
      return {
        ok: false,
        status: response.status,
        message: getErrorMessage(payload, "Не удалось отменить заказ"),
      };
    }

    return { ok: true, data: null };
  } catch (error) {
    return {
      ok: false,
      message: error instanceof Error ? error.message : "Не удалось отменить заказ",
    };
  }
}
