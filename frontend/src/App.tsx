import { useEffect, useMemo, useState } from "react";
import {
  BadgeCheck,
  Cherry,
  Minus,
  Plus,
  RefreshCw,
  Send,
  ShoppingBag,
  Sparkles,
  UserRound,
} from "lucide-react";

import { AuthResult, authenticateTelegram, checkBackendReady, getApiBaseUrl } from "./api";
import { getInitData, getTelegramUser, getTelegramWebApp } from "./telegram";

type Product = {
  id: number;
  name: string;
  description: string;
  price: number;
  imageUrl: string;
  tags: string[];
};

type CartItem = Product & { quantity: number };

const products: Product[] = [
  {
    id: 1,
    name: "Клубника Classic",
    description: "Свежая клубника, темный и молочный шоколад, аккуратный декор.",
    price: 1890,
    imageUrl:
      "https://images.unsplash.com/photo-1601000938259-9e920b2f8fb5?auto=format&fit=crop&w=900&q=85",
    tags: ["12 шт", "хит"],
  },
  {
    id: 2,
    name: "Berry Gift Box",
    description: "Подарочный микс ягод в шоколаде с открыткой и лентой.",
    price: 2490,
    imageUrl:
      "https://images.unsplash.com/photo-1587314168485-3236d6710814?auto=format&fit=crop&w=900&q=85",
    tags: ["подарок", "ассорти"],
  },
  {
    id: 3,
    name: "Фрукты в шоколаде",
    description: "Банан, апельсин, клубника и сезонные фрукты в бельгийском шоколаде.",
    price: 2190,
    imageUrl:
      "https://images.unsplash.com/photo-1511381939415-e44015466834?auto=format&fit=crop&w=900&q=85",
    tags: ["набор", "сезон"],
  },
];

function formatPrice(value: number): string {
  return new Intl.NumberFormat("ru-RU").format(value);
}

export function App() {
  const webApp = getTelegramWebApp();
  const telegramUser = getTelegramUser();
  const initData = getInitData();
  const [authResult, setAuthResult] = useState<AuthResult | null>(null);
  const [readyResult, setReadyResult] = useState<AuthResult | null>(null);
  const [isAuthenticating, setIsAuthenticating] = useState(false);
  const [cart, setCart] = useState<CartItem[]>([]);

  const total = useMemo(
    () => cart.reduce((sum, item) => sum + item.price * item.quantity, 0),
    [cart],
  );

  useEffect(() => {
    webApp?.ready();
    webApp?.expand();
    void checkBackendReady().then(setReadyResult);
  }, [webApp]);

  async function handleAuth() {
    setIsAuthenticating(true);
    const result = await authenticateTelegram();
    setAuthResult(result);
    setIsAuthenticating(false);

    if (result.ok) {
      webApp?.HapticFeedback?.notificationOccurred("success");
    } else {
      webApp?.HapticFeedback?.notificationOccurred("error");
    }
  }

  function addToCart(product: Product) {
    setCart((current) => {
      const existing = current.find((item) => item.id === product.id);
      if (existing) {
        return current.map((item) =>
          item.id === product.id ? { ...item, quantity: item.quantity + 1 } : item,
        );
      }
      return [...current, { ...product, quantity: 1 }];
    });
    webApp?.HapticFeedback?.impactOccurred("light");
  }

  function removeFromCart(productId: number) {
    setCart((current) =>
      current.flatMap((item) => {
        if (item.id !== productId) return [item];
        if (item.quantity === 1) return [];
        return [{ ...item, quantity: item.quantity - 1 }];
      }),
    );
  }

  return (
    <main className="app-shell">
      <section className="topbar" aria-label="Chokoberry">
        <div className="brand-mark">
          <Cherry size={22} aria-hidden="true" />
        </div>
        <div>
          <h1>Chokoberry</h1>
          <p>Telegram Mini App</p>
        </div>
        <div className="status-dot" data-ready={readyResult?.ok ? "true" : "false"} />
      </section>

      <section className="auth-panel" aria-label="Telegram authentication">
        <div className="auth-copy">
          <div className="eyebrow">
            <BadgeCheck size={16} aria-hidden="true" />
            Auth debug
          </div>
          <h2>{telegramUser?.first_name ?? "Проверка Telegram входа"}</h2>
          <p>
            API: <span>{getApiBaseUrl()}</span>
          </p>
        </div>

        <button className="primary-button" type="button" onClick={handleAuth} disabled={isAuthenticating}>
          {isAuthenticating ? <RefreshCw size={18} aria-hidden="true" /> : <Send size={18} aria-hidden="true" />}
          {isAuthenticating ? "Проверяю" : "Войти"}
        </button>

        <div className="debug-grid">
          <div>
            <span>Telegram</span>
            <strong>{webApp ? "inside" : "outside"}</strong>
          </div>
          <div>
            <span>initData</span>
            <strong>{initData ? `${initData.length} chars` : "empty"}</strong>
          </div>
          <div>
            <span>Backend</span>
            <strong>{readyResult?.ok ? "ready" : "waiting"}</strong>
          </div>
        </div>

        {authResult && (
          <div className={authResult.ok ? "notice success" : "notice error"}>
            {authResult.ok ? (
              <>
                <UserRound size={17} aria-hidden="true" />
                <span>
                  @{authResult.user.username ?? "no_username"} · {authResult.user.tg_user_id}
                </span>
              </>
            ) : (
              <span>{authResult.message}</span>
            )}
          </div>
        )}
      </section>

      <section className="section-title">
        <div>
          <h2>Витрина</h2>
          <p>Заглушка каталога до подключения backend API.</p>
        </div>
        <Sparkles size={22} aria-hidden="true" />
      </section>

      <section className="catalog" aria-label="Product catalog">
        {products.map((product) => (
          <article className="product-card" key={product.id}>
            <img src={product.imageUrl} alt={product.name} />
            <div className="product-content">
              <div className="tag-row">
                {product.tags.map((tag) => (
                  <span key={tag}>{tag}</span>
                ))}
              </div>
              <h3>{product.name}</h3>
              <p>{product.description}</p>
              <div className="product-footer">
                <strong>{formatPrice(product.price)} ₽</strong>
                <button type="button" onClick={() => addToCart(product)} aria-label={`Добавить ${product.name}`}>
                  <Plus size={18} aria-hidden="true" />
                </button>
              </div>
            </div>
          </article>
        ))}
      </section>

      <section className="cart-panel" aria-label="Cart">
        <div className="cart-header">
          <div>
            <h2>Корзина</h2>
            <p>{cart.length ? `${cart.length} поз.` : "Пока пусто"}</p>
          </div>
          <ShoppingBag size={22} aria-hidden="true" />
        </div>

        {cart.length > 0 && (
          <div className="cart-items">
            {cart.map((item) => (
              <div className="cart-item" key={item.id}>
                <span>{item.name}</span>
                <div className="stepper">
                  <button type="button" onClick={() => removeFromCart(item.id)} aria-label="Уменьшить количество">
                    <Minus size={16} aria-hidden="true" />
                  </button>
                  <strong>{item.quantity}</strong>
                  <button type="button" onClick={() => addToCart(item)} aria-label="Увеличить количество">
                    <Plus size={16} aria-hidden="true" />
                  </button>
                </div>
              </div>
            ))}
            <div className="cart-total">
              <span>Итого</span>
              <strong>{formatPrice(total)} ₽</strong>
            </div>
          </div>
        )}
      </section>
    </main>
  );
}
