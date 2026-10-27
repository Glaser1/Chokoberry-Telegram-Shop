import { useEffect, useMemo, useRef, useState } from "react";
import {
  ArrowLeft,
  BadgeCheck,
  ClipboardCheck,
  Clock3,
  LoaderCircle,
  Maximize2,
  Minus,
  Plus,
  RefreshCw,
  Send,
  ShoppingBag,
  Sparkles,
  Trash2,
  X,
} from "lucide-react";

import {
  AuthResult,
  Cart,
  Order,
  PaymentMethod,
  Product,
  addCartItem,
  authenticateTelegram,
  checkBackendReady,
  createOrder,
  cancelOrder,
  deleteCartItem,
  getCart,
  getOrder,
  getPaymentQrUrl,
  getProductImageSrc,
  getProducts,
  setOrderPaymentMethod,
} from "./api";
import { getInitData, getTelegramUser, getTelegramWebApp } from "./telegram";

const fallbackImages = [
  "https://images.unsplash.com/photo-1587314168485-3236d6710814?auto=format&fit=crop&w=900&q=85",
  "https://images.unsplash.com/photo-1601000938259-9e920b2f8fb5?auto=format&fit=crop&w=900&q=85",
  "https://images.unsplash.com/photo-1511381939415-e44015466834?auto=format&fit=crop&w=900&q=85",
];

const ACTIVE_ORDER_STORAGE_KEY = "chokoberry.activeOrderId";
const MOSCOW_TIME_ZONE = "Europe/Moscow";
const STORE_OPEN_HOUR = 10;
const STORE_CLOSE_HOUR = 22;

type AppPage = "catalog" | "product" | "checkout" | "order";

type ProductCategoryGroup = {
  key: string;
  title: string;
  products: Product[];
  isUncategorized: boolean;
};

const PAYMENT_METHOD_LABELS: Record<PaymentMethod, string> = {
  cash: "Наличными",
  bank_transfer: "Банковский перевод",
};

const PAYMENT_METHOD_HINTS: Record<PaymentMethod, string> = {
  cash: "Оплата курьеру при получении заказа.",
  bank_transfer: "После подтверждения заказа появится QR для перевода.",
};

function formatPrice(value: number): string {
  return new Intl.NumberFormat("ru-RU").format(value);
}

function getProductImage(product: Product): string {
  return getProductImageSrc(product) ?? fallbackImages[product.id % fallbackImages.length];
}

function getProductCategoryTitle(product: Product): string {
  if (product.category?.title) {
    return product.category.title;
  }

  if (product.category_title) {
    return product.category_title;
  }

  if (product.category_id != null) {
    return `Категория #${product.category_id}`;
  }

  return "Без категории";
}

function groupProductsByCategory(products: Product[]): ProductCategoryGroup[] {
  const groups = new Map<string, ProductCategoryGroup>();

  for (const product of products) {
    const categoryId = product.category_id ?? product.category?.id ?? null;
    const isUncategorized = categoryId === null;
    const key = isUncategorized ? "uncategorized" : `category-${categoryId}`;

    if (!groups.has(key)) {
      groups.set(key, {
        key,
        title: getProductCategoryTitle(product),
        products: [],
        isUncategorized,
      });
    }

    groups.get(key)?.products.push(product);
  }

  return Array.from(groups.values()).sort((firstGroup, secondGroup) => {
    if (firstGroup.isUncategorized !== secondGroup.isUncategorized) {
      return firstGroup.isUncategorized ? 1 : -1;
    }

    return firstGroup.title.localeCompare(secondGroup.title, "ru");
  });
}

function getCategorySectionId(categoryKey: string): string {
  return `catalog-${categoryKey}`;
}

function isOrderConfirmed(status: string): boolean {
  return ["delivering", "completed"].includes(status);
}

function canShowPaymentQr(status: string, paymentMethod: PaymentMethod): boolean {
  return paymentMethod === "bank_transfer" && status === "delivering";
}

function isTerminalOrderStatus(status: string): boolean {
  return ["cancelled", "completed"].includes(status);
}

function shouldPollOrder(status: string): boolean {
  return Boolean(status) && !isTerminalOrderStatus(status);
}

function getMoscowTimeParts(date: Date): { hour: number; minute: number } {
  const parts = new Intl.DateTimeFormat("ru-RU", {
    timeZone: MOSCOW_TIME_ZONE,
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  }).formatToParts(date);
  const hour = Number(parts.find((part) => part.type === "hour")?.value ?? 0);
  const minute = Number(parts.find((part) => part.type === "minute")?.value ?? 0);

  return { hour, minute };
}

function isStoreOpen(date: Date): boolean {
  const { hour } = getMoscowTimeParts(date);
  return hour >= STORE_OPEN_HOUR && hour < STORE_CLOSE_HOUR;
}

function formatMoscowTime(date: Date): string {
  return new Intl.DateTimeFormat("ru-RU", {
    timeZone: MOSCOW_TIME_ZONE,
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  }).format(date);
}

function getStoredActiveOrderId(): number | null {
  const value = window.localStorage.getItem(ACTIVE_ORDER_STORAGE_KEY);

  if (!value) {
    return null;
  }

  const orderId = Number(value);
  return Number.isInteger(orderId) && orderId > 0 ? orderId : null;
}

function storeActiveOrderId(orderId: number): void {
  window.localStorage.setItem(ACTIVE_ORDER_STORAGE_KEY, String(orderId));
}

function clearStoredActiveOrderId(): void {
  window.localStorage.removeItem(ACTIVE_ORDER_STORAGE_KEY);
}

function getPaymentMethodLabel(paymentMethod: PaymentMethod | null | undefined): string {
  return paymentMethod ? PAYMENT_METHOD_LABELS[paymentMethod] : "Не выбран";
}

function ChocolateCursor() {
  const cursorRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const pointerQuery = window.matchMedia("(hover: hover) and (pointer: fine)");
    let animationFrameId = 0;

    function syncCursorMode() {
      document.documentElement.classList.toggle("chocolate-cursor-enabled", pointerQuery.matches);
    }

    function handleMouseMove(event: MouseEvent) {
      if (!pointerQuery.matches || !cursorRef.current) {
        return;
      }

      const x = event.clientX;
      const y = event.clientY;

      window.cancelAnimationFrame(animationFrameId);
      animationFrameId = window.requestAnimationFrame(() => {
        cursorRef.current?.style.setProperty("--cursor-x", `${x}px`);
        cursorRef.current?.style.setProperty("--cursor-y", `${y}px`);
      });
    }

    syncCursorMode();
    window.addEventListener("mousemove", handleMouseMove);
    pointerQuery.addEventListener("change", syncCursorMode);

    return () => {
      window.cancelAnimationFrame(animationFrameId);
      window.removeEventListener("mousemove", handleMouseMove);
      pointerQuery.removeEventListener("change", syncCursorMode);
      document.documentElement.classList.remove("chocolate-cursor-enabled");
    };
  }, []);

  return (
    <div className="chocolate-cursor" ref={cursorRef} aria-hidden="true">
      <svg viewBox="0 0 32 32" focusable="false">
        <path
          d="M16.7 5.4c-1.7-1.4-3.7-1.8-5.7-1 1.1 1.2 1.5 2.5 1.2 4 1.6-.8 3.1-1.7 4.5-3z"
          fill="#2f7f68"
        />
        <path
          d="M16.7 5.4c.8-1.9 2.5-3.1 4.6-3.3.1 2.1-.8 3.8-2.7 5-.4-.7-1.1-1.2-1.9-1.7z"
          fill="#245f50"
        />
        <path
          d="M17.8 6.8c5.8 1.1 8.8 6.2 7.3 12-1.4 5.4-6.7 10-11.1 9.1-4.5-.9-7.5-7.1-6-12.5 1.6-5.8 5.2-9.5 9.8-8.6z"
          fill="#cc155f"
        />
        <path
          d="M17.8 6.8c4.3.8 7 3.7 7.6 7.4-1.3-.8-2.7-1-4.1-.4-1.1.5-1.9.4-2.8-.3-1.1-.9-2.5-.8-3.6 0-1 .8-1.8.8-2.9.2-1-.6-2.1-.6-3.2-.1 1.7-4.7 5-7.6 9-6.8z"
          fill="#623313"
        />
        <path
          d="M12.5 13.5c.8.4 1.6.3 2.4-.2 1.1-.8 2.5-.9 3.6-.1.9.7 1.7.8 2.8.3 1.4-.6 2.8-.4 4.1.4.3 1.5.2 3.1-.2 4.9-.2.9-.6 1.7-1 2.4-.2-.8-.7-1.3-1.3-1.4-.8-.1-1.3.5-1.4 1.7l-.2 2.5c-.8.9-1.7 1.7-2.7 2.3l.1-3.4c0-1.2-.5-1.9-1.3-1.9-.9 0-1.4.7-1.5 1.9l-.1 4.5c-.7.3-1.3.4-1.9.3-1.4-.3-2.7-1-3.7-2.2l.2-3.1c.1-1.2-.4-1.9-1.2-2-.6 0-1.1.4-1.4 1.1-.7-1.9-.9-4-.3-6 .2-.8.4-1.5.7-2.1 1.1-.5 2.2-.5 3.3.1z"
          fill="#623313"
        />
        <g fill="#ffd7e3">
          <circle cx="12.3" cy="16.7" r=".75" />
          <circle cx="17" cy="17.3" r=".72" />
          <circle cx="21" cy="16.6" r=".68" />
          <circle cx="13.5" cy="22" r=".68" />
          <circle cx="19.4" cy="23" r=".72" />
        </g>
      </svg>
      <span className="chocolate-cursor-drop drop-one" />
      <span className="chocolate-cursor-drop drop-two" />
    </div>
  );
}

export function App() {
  const webApp = getTelegramWebApp();
  const telegramUser = getTelegramUser();
  const initData = getInitData();
  const catalogScrollYRef = useRef(0);
  const shouldRestoreCatalogScrollRef = useRef(false);
  const [authResult, setAuthResult] = useState<AuthResult | null>(null);
  const [readyResult, setReadyResult] = useState<AuthResult | null>(null);
  const [products, setProducts] = useState<Product[]>([]);
  const [cart, setCart] = useState<Cart | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [isAuthenticating, setIsAuthenticating] = useState(false);
  const [isProductsLoading, setIsProductsLoading] = useState(true);
  const [pendingProductId, setPendingProductId] = useState<number | null>(null);
  const [removingProductId, setRemovingProductId] = useState<number | null>(null);
  const [selectedProductId, setSelectedProductId] = useState<number | null>(null);
  const [selectedAmount, setSelectedAmount] = useState(1);
  const [customerPhone, setCustomerPhone] = useState("");
  const [customerPhoneError, setCustomerPhoneError] = useState<string | null>(null);
  const [deliveryAddress, setDeliveryAddress] = useState("");
  const [paymentMethod, setPaymentMethod] = useState<PaymentMethod>("bank_transfer");
  const [orderComment, setOrderComment] = useState("");
  const [isCreatingOrder, setIsCreatingOrder] = useState(false);
  const [isRefreshingOrder, setIsRefreshingOrder] = useState(false);
  const [isUpdatingPaymentMethod, setIsUpdatingPaymentMethod] = useState(false);
  const [isDeletingOrder, setIsDeletingOrder] = useState(false);
  const [createdOrder, setCreatedOrder] = useState<Order | null>(null);
  const [currentPage, setCurrentPage] = useState<AppPage>("catalog");
  const [isProductImageOpen, setIsProductImageOpen] = useState(false);
  const [currentTime, setCurrentTime] = useState(() => new Date());

  const productsById = useMemo(
    () => new Map(products.map((product) => [product.id, product])),
    [products],
  );

  const productCategoryGroups = useMemo(() => groupProductsByCategory(products), [products]);

  const selectedProduct = selectedProductId ? productsById.get(selectedProductId) : undefined;

  const cartItems = useMemo(
    () =>
      (cart?.items ?? []).map((item) => ({
        ...item,
        product: productsById.get(item.product_id),
      })),
    [cart, productsById],
  );

  const total = useMemo(
    () =>
      cartItems.reduce((sum, item) => {
        return sum + (item.product?.price ?? 0) * item.amount;
      }, 0),
    [cartItems],
  );

  const createdOrderStatus = createdOrder?.status.toLowerCase() ?? "";
  const createdOrderPaymentMethod = createdOrder?.payment_method ?? "cash";
  const hasActiveOrder = Boolean(createdOrder && !isTerminalOrderStatus(createdOrderStatus));
  const shouldShowPaymentQr = canShowPaymentQr(createdOrderStatus, createdOrderPaymentMethod);
  const shouldShowCashPaymentInfo = createdOrderPaymentMethod === "cash" && createdOrderStatus === "delivering";
  const shouldShowFinalOrderState = ["completed", "cancelled"].includes(createdOrderStatus);
  const canDeleteCreatedOrder = createdOrderStatus === "new";
  const storeIsOpen = isStoreOpen(currentTime);
  const moscowTime = formatMoscowTime(currentTime);

  useEffect(() => {
    webApp?.ready();
    webApp?.expand();
    void checkBackendReady().then(setReadyResult);
  }, [webApp]);

  useEffect(() => {
    const intervalId = window.setInterval(() => {
      setCurrentTime(new Date());
    }, 60_000);

    return () => window.clearInterval(intervalId);
  }, []);

  useEffect(() => {
    if (!initData || authResult?.ok || isAuthenticating) {
      return;
    }

    let isCancelled = false;

    async function authenticateOnStart() {
      setIsAuthenticating(true);
      const result = await authenticateTelegram();

      if (isCancelled) {
        return;
      }

      setAuthResult(result);
      setIsAuthenticating(false);

      if (result.ok) {
        await loadCart();
        return;
      }

      setMessage(result.message);
    }

    void authenticateOnStart();

    return () => {
      isCancelled = true;
    };
  }, [authResult, initData, isAuthenticating]);

  useEffect(() => {
    async function loadProducts() {
      setIsProductsLoading(true);
      const result = await getProducts();
      setIsProductsLoading(false);

      if (result.ok) {
        setProducts(result.data);
        setSelectedProductId((currentProductId) => currentProductId ?? result.data[0]?.id ?? null);
        return;
      }

      setMessage(result.message);
    }

    void loadProducts();
  }, []);

  useEffect(() => {
    if (!initData) {
      return;
    }

    const storedOrderId = getStoredActiveOrderId();

    if (!storedOrderId) {
      return;
    }

    const orderId = storedOrderId;
    let isCancelled = false;

    async function restoreActiveOrder() {
      const result = await getOrder(orderId);

      if (isCancelled) {
        return;
      }

      if (!result.ok) {
        if (result.status === 403 || result.status === 404) {
          clearStoredActiveOrderId();
        }
        return;
      }

      const status = result.data.status.toLowerCase();

      if (isTerminalOrderStatus(status)) {
        clearStoredActiveOrderId();
        return;
      }

      setCreatedOrder(result.data);
      setCurrentPage("order");
    }

    void restoreActiveOrder();

    return () => {
      isCancelled = true;
    };
  }, [initData]);

  useEffect(() => {
    if (!createdOrder) {
      return;
    }

    if (isTerminalOrderStatus(createdOrderStatus)) {
      clearStoredActiveOrderId();
      return;
    }

    storeActiveOrderId(createdOrder.id);
  }, [createdOrder, createdOrderStatus]);

  useEffect(() => {
    if (!createdOrder || !shouldPollOrder(createdOrderStatus)) {
      return;
    }

    let isCancelled = false;

    const intervalId = window.setInterval(async () => {
      const result = await getOrder(createdOrder.id);

      if (isCancelled) {
        return;
      }

      if (result.ok) {
        setCreatedOrder(result.data);
      }
    }, 5000);

    return () => {
      isCancelled = true;
      window.clearInterval(intervalId);
    };
  }, [createdOrder, createdOrderStatus]);

  useEffect(() => {
    if (currentPage !== "catalog" || !shouldRestoreCatalogScrollRef.current) {
      return;
    }

    shouldRestoreCatalogScrollRef.current = false;
    const animationFrameId = window.requestAnimationFrame(() => {
      window.scrollTo({
        top: catalogScrollYRef.current,
        left: 0,
        behavior: "auto",
      });
    });

    return () => window.cancelAnimationFrame(animationFrameId);
  }, [currentPage, products.length]);

  async function loadCart() {
    const result = await getCart();

    if (result.ok) {
      setCart(result.data);
      return true;
    }

    setMessage(result.message);
    return false;
  }

  async function handleAddToCart(productId: number, amount = 1) {
    setMessage(null);
    setPendingProductId(productId);

    if (!authResult?.ok) {
      const auth = await authenticateTelegram();
      setAuthResult(auth);

      if (!auth.ok) {
        setPendingProductId(null);
        setMessage(auth.message);
        webApp?.HapticFeedback?.notificationOccurred("error");
        return;
      }
    }

    const result = await addCartItem(productId, amount);
    setPendingProductId(null);

    if (result.ok) {
      setCart(result.data);
      webApp?.HapticFeedback?.impactOccurred("light");
      return;
    }

    setMessage(result.message);
    webApp?.HapticFeedback?.notificationOccurred("error");
  }

  async function handleAddSelectedProduct(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!selectedProduct) {
      setMessage("Выберите товар из меню.");
      return;
    }

    await handleAddToCart(selectedProduct.id, selectedAmount);
  }

  function handleScrollToCategory(categoryKey: string) {
    document.getElementById(getCategorySectionId(categoryKey))?.scrollIntoView({
      behavior: "smooth",
      block: "start",
    });
  }

  function handleOpenProduct(productId: number) {
    catalogScrollYRef.current = window.scrollY;
    setSelectedProductId(productId);
    setSelectedAmount(1);
    setIsProductImageOpen(false);
    setCurrentPage("product");
  }

  function handleReturnToCatalog() {
    shouldRestoreCatalogScrollRef.current = currentPage === "product";
    setCurrentPage("catalog");
  }

  async function handleRemoveFromCart(productId: number) {
    setMessage(null);
    setRemovingProductId(productId);
    const result = await deleteCartItem(productId, 1);
    setRemovingProductId(null);

    if (result.ok) {
      setCart(result.data);
      webApp?.HapticFeedback?.impactOccurred("medium");
      return;
    }

    setMessage(result.message);
    webApp?.HapticFeedback?.notificationOccurred("error");
  }

  async function handleCreateOrder(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage(null);
    setCustomerPhoneError(null);

    if (!storeIsOpen) {
      setMessage("Сейчас магазин закрыт. Заказ можно оформить с 10:00 до 22:00 по Москве.");
      webApp?.HapticFeedback?.notificationOccurred("error");
      return;
    }

    if (!cartItems.length) {
      setMessage("Корзина пуста.");
      return;
    }

    if (!customerPhone.trim()) {
      setCustomerPhoneError("Укажите корректный российский номер телефона.");
      return;
    }

    if (!deliveryAddress.trim()) {
      setMessage("Укажите адрес");
      return;
    }

    if (!authResult?.ok) {
      const auth = await authenticateTelegram();
      setAuthResult(auth);

      if (!auth.ok) {
        setMessage(auth.message);
        webApp?.HapticFeedback?.notificationOccurred("error");
        return;
      }
    }

    setIsCreatingOrder(true);
    const result = await createOrder({
      customer_phone: customerPhone.trim(),
      address: deliveryAddress.trim(),
      payment_method: paymentMethod,
      comment: orderComment.trim() || null,
    });
    setIsCreatingOrder(false);

    if (result.ok) {
      setCreatedOrder(result.data);
      setCart(null);
      setCurrentPage("order");
      webApp?.HapticFeedback?.notificationOccurred("success");
      return;
    }

    if (result.status === 422) {
      setCustomerPhoneError(result.message);
    }

    setMessage(result.message);
    webApp?.HapticFeedback?.notificationOccurred("error");
  }

  async function handleRefreshOrder() {
    if (!createdOrder) {
      return;
    }

    setIsRefreshingOrder(true);
    const result = await getOrder(createdOrder.id);
    setIsRefreshingOrder(false);

    if (result.ok) {
      setCreatedOrder(result.data);
      webApp?.HapticFeedback?.impactOccurred("light");
      return;
    }

    setMessage(result.message);
    webApp?.HapticFeedback?.notificationOccurred("error");
  }

  async function handleChangeOrderPaymentMethod(nextPaymentMethod: PaymentMethod) {
    if (!createdOrder || createdOrder.payment_method === nextPaymentMethod || isTerminalOrderStatus(createdOrderStatus)) {
      return;
    }

    setMessage(null);
    setIsUpdatingPaymentMethod(true);
    const result = await setOrderPaymentMethod(createdOrder.id, nextPaymentMethod);
    setIsUpdatingPaymentMethod(false);

    if (result.ok) {
      setCreatedOrder(result.data);
      webApp?.HapticFeedback?.impactOccurred("light");
      return;
    }

    setMessage(result.message);
    webApp?.HapticFeedback?.notificationOccurred("error");
  }

  async function handleCancelOrder() {
    if (!createdOrder || !canDeleteCreatedOrder || isDeletingOrder) {
      return;
    }

    const confirmed = window.confirm("Отменить заказ? После отмены его нельзя будет восстановить.");

    if (!confirmed) {
      return;
    }

    setMessage(null);
    setIsDeletingOrder(true);
    const result = await cancelOrder(createdOrder.id);
    setIsDeletingOrder(false);

    if (result.ok) {
      clearStoredActiveOrderId();
      setCreatedOrder(null);
      setCurrentPage("catalog");
      setMessage("Заказ отменен. Можно оформить новый.");
      webApp?.HapticFeedback?.notificationOccurred("success");
      return;
    }

    setMessage(result.message);
    webApp?.HapticFeedback?.notificationOccurred("error");
  }

  return (
    <main className="app-shell">
      <ChocolateCursor />
      <section className="topbar" aria-label="Chokoberry">
        <div className="brand-mark">
          <img src="/chokoberry-logo.svg" alt="" aria-hidden="true" />
        </div>
        <div>
          <h1>Chokoberry</h1>
          <p>Фрукты и ягоды в шоколаде</p>
        </div>
        <div className="status-dot" data-ready={readyResult?.ok ? "true" : "false"} />
      </section>

      {message && <div className="notice error">{message}</div>}

      <nav className="page-nav" aria-label="Разделы приложения">
        <button
          type="button"
          data-active={currentPage === "catalog" || currentPage === "product" ? "true" : undefined}
          onClick={handleReturnToCatalog}
        >
          Меню
        </button>
        <button
          type="button"
          data-active={currentPage === "checkout" ? "true" : undefined}
          onClick={() => setCurrentPage("checkout")}
        >
          Корзина
          {cartItems.length > 0 && <span>{cartItems.length}</span>}
        </button>
        <button
          type="button"
          data-active={currentPage === "order" ? "true" : undefined}
          onClick={() => setCurrentPage("order")}
        >
          Заказ
          {hasActiveOrder && <span />}
        </button>
      </nav>

      {!storeIsOpen && (
        <section className="store-hours-banner" aria-label="Store closed">
          <Clock3 size={20} aria-hidden="true" />
          <div>
            <strong>Сейчас заказы не принимаем</strong>
            <span>Работаем с 10:00 до 22:00 по Москве. Сейчас {moscowTime}.</span>
          </div>
        </section>
      )}

      {currentPage === "catalog" && (
        <>
          <section className="section-title">
            <div>
              <h2>Витрина</h2>
              <p>{isProductsLoading ? "Загружаю меню" : `${products.length} товаров доступно`}</p>
            </div>
            <Sparkles size={22} aria-hidden="true" />
          </section>

          {!isProductsLoading && productCategoryGroups.length > 1 && (
            <nav className="category-jump-nav" aria-label="Категории товаров">
              {productCategoryGroups.map((group) => (
                <button
                  type="button"
                  key={group.key}
                  onClick={() => handleScrollToCategory(group.key)}
                >
                  <span>{group.title}</span>
                  <strong>{group.products.length}</strong>
                </button>
              ))}
            </nav>
          )}

          <section className="catalog" aria-label="Product catalog">
            {isProductsLoading && (
              <div className="catalog-grid" aria-hidden="true">
                {[1, 2, 3, 4].map((item) => <div className="product-card skeleton" key={item} />)}
              </div>
            )}

            {!isProductsLoading && productCategoryGroups.length === 0 && (
              <div className="empty-catalog">
                <strong>Витрина пока пустая</strong>
                <span>Здесь появятся ягоды и фрукты в шоколаде.</span>
              </div>
            )}

            {!isProductsLoading &&
              productCategoryGroups.map((group) => (
                <section
                  className="catalog-category"
                  id={getCategorySectionId(group.key)}
                  key={group.key}
                  aria-label={group.title}
                >
                  <div className="catalog-category-header">
                    <h3>{group.title}</h3>
                    <span>{group.products.length} шт.</span>
                  </div>

                  <div className="catalog-grid">
                    {group.products.map((product) => (
                      <article
                        className="product-card"
                        key={product.id}
                      >
                        <img src={getProductImage(product)} alt={product.name} />
                        <div className="product-content">
                          <div className="tag-row">
                            <span>{product.weight}</span>
                            <span>{product.ingredients}</span>
                          </div>
                          <h3>{product.name}</h3>
                          <p>{product.description}</p>
                          <div className="product-footer">
                            <strong>{formatPrice(product.price)} ₽</strong>
                            <div className="product-card-actions">
                              <button
                                type="button"
                                onClick={() => handleOpenProduct(product.id)}
                                aria-label={`Открыть ${product.name}`}
                              >
                                <Maximize2 size={18} aria-hidden="true" />
                              </button>
                              <button
                                type="button"
                                onClick={() => handleAddToCart(product.id)}
                                disabled={pendingProductId === product.id}
                                aria-label={`Добавить ${product.name} в корзину`}
                              >
                                {pendingProductId === product.id ? (
                                  <LoaderCircle size={18} aria-hidden="true" />
                                ) : (
                                  <Plus size={18} aria-hidden="true" />
                                )}
                              </button>
                            </div>
                          </div>
                        </div>
                      </article>
                    ))}
                  </div>
                </section>
              ))}
          </section>
        </>
      )}

      {currentPage === "product" && selectedProduct && (
        <section className="product-detail-panel" aria-label="Product details">
          <div className="detail-toolbar">
            <button type="button" onClick={handleReturnToCatalog} aria-label="Вернуться в меню">
              <ArrowLeft size={18} aria-hidden="true" />
            </button>
            <span>Товар</span>
          </div>

          <button
            className="product-detail-image"
            type="button"
            onClick={() => setIsProductImageOpen(true)}
            aria-label="Открыть фото на весь экран"
          >
            <img src={getProductImage(selectedProduct)} alt={selectedProduct.name} />
            <span>
              <Maximize2 size={17} aria-hidden="true" />
            </span>
          </button>

          <div className="product-detail-copy">
            <div className="tag-row">
              <span>{selectedProduct.weight}</span>
              <span>{selectedProduct.ingredients}</span>
            </div>
            <h2>{selectedProduct.name}</h2>
            <p>{selectedProduct.description}</p>
            <strong>{formatPrice(selectedProduct.price)} ₽</strong>
          </div>

          {selectedProduct.macros && (
            <section className="product-macros" aria-labelledby="product-macros-title">
              <h3 id="product-macros-title">КБЖУ</h3>
              <dl>
                <div>
                  <dt>Калории</dt>
                  <dd>{selectedProduct.macros.kcal} ккал</dd>
                </div>
                <div>
                  <dt>Белки</dt>
                  <dd>{selectedProduct.macros.protein}</dd>
                </div>
                <div>
                  <dt>Жиры</dt>
                  <dd>{selectedProduct.macros.fat}</dd>
                </div>
                <div>
                  <dt>Углеводы</dt>
                  <dd>{selectedProduct.macros.carbs}</dd>
                </div>
              </dl>
            </section>
          )}

          <form className="add-form" onSubmit={handleAddSelectedProduct}>
            <div className="amount-control" aria-label="Количество">
              <button
                type="button"
                onClick={() => setSelectedAmount((amount) => Math.max(1, amount - 1))}
                aria-label="Уменьшить количество"
              >
                <Minus size={16} aria-hidden="true" />
              </button>
              <strong>{selectedAmount}</strong>
              <button
                type="button"
                onClick={() => setSelectedAmount((amount) => amount + 1)}
                aria-label="Увеличить количество"
              >
                <Plus size={16} aria-hidden="true" />
              </button>
            </div>

            <button className="primary-button" type="submit" disabled={pendingProductId === selectedProduct.id}>
              {pendingProductId === selectedProduct.id ? <LoaderCircle size={18} aria-hidden="true" /> : <Plus size={18} aria-hidden="true" />}
              {pendingProductId === selectedProduct.id ? "Добавляю" : "Добавить в корзину"}
            </button>
          </form>
        </section>
      )}

      {currentPage === "product" && !selectedProduct && (
        <section className="product-detail-panel" aria-label="Product not selected">
          <div className="cart-header">
            <div>
              <h2>Товар не выбран</h2>
              <p>Откройте карточку из меню</p>
            </div>
            <Sparkles size={22} aria-hidden="true" />
          </div>
          <button className="primary-button" type="button" onClick={handleReturnToCatalog}>
            В меню
          </button>
        </section>
      )}

      {currentPage === "checkout" && (
        <>
          <section className="cart-panel" aria-label="Cart">
            <div className="cart-header">
              <div>
                <h2>Корзина</h2>
                <p>{cartItems.length ? `${cartItems.length} поз.` : "Пока пусто"}</p>
              </div>
              <ShoppingBag size={22} aria-hidden="true" />
            </div>

            {cartItems.length === 0 && (
              <div className="empty-cart">
                <span>Добавь первый набор из витрины</span>
              </div>
            )}

            {cartItems.length > 0 && (
              <div className="cart-items">
                {cartItems.map((item) => (
                  <div className="cart-item" key={item.product_id}>
                    <div className="cart-item-copy">
                      <span>{item.product?.name ?? `Товар #${item.product_id}`}</span>
                      <small>
                        {item.amount} шт.
                        {item.product ? ` · ${formatPrice(item.product.price * item.amount)} ₽` : ""}
                      </small>
                    </div>
                    <div className="cart-actions">
                      <button
                        type="button"
                        onClick={() => handleAddToCart(item.product_id)}
                        disabled={pendingProductId === item.product_id}
                        aria-label="Добавить еще одну штуку"
                      >
                        <Plus size={16} aria-hidden="true" />
                      </button>
                      <button
                        type="button"
                        onClick={() => handleRemoveFromCart(item.product_id)}
                        disabled={removingProductId === item.product_id}
                        aria-label="Уменьшить количество"
                      >
                        {removingProductId === item.product_id ? (
                          <LoaderCircle size={16} aria-hidden="true" />
                        ) : (
                          <Minus size={16} aria-hidden="true" />
                        )}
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

          {hasActiveOrder && (
            <section className="checkout-panel" aria-label="Active order notice">
              <div className="cart-header">
                <div>
                  <h2>Заказ уже создан</h2>
                  <p>Новый заказ можно оформить после завершения активного</p>
                </div>
                <Clock3 size={22} aria-hidden="true" />
              </div>
              <button className="primary-button" type="button" onClick={() => setCurrentPage("order")}>
                Перейти к заказу
              </button>
            </section>
          )}

          {cartItems.length > 0 && !hasActiveOrder && (
            <section className="checkout-panel" aria-label="Checkout">
              <div className="cart-header">
                <div>
                  <h2>Оформление</h2>
                  <p>
                    {storeIsOpen
                      ? "Оператор подтвердит заказ перед оплатой"
                      : "Заказ можно оформить с 10:00 до 22:00 по Москве"}
                  </p>
                </div>
                <ClipboardCheck size={22} aria-hidden="true" />
              </div>

              {!storeIsOpen && (
                <div className="notice warning">
                  <Clock3 size={18} aria-hidden="true" />
                  Сейчас магазин закрыт. Возвращайтесь после 10:00 по Москве.
                </div>
              )}

              <form className="checkout-form" onSubmit={handleCreateOrder}>
                <label>
                  <span>Телефон (обязательно)</span>
                  <input
                    type="tel"
                    inputMode="tel"
                    autoComplete="tel"
                    placeholder="+7 999 123-45-67"
                    value={customerPhone}
                    aria-invalid={customerPhoneError ? "true" : "false"}
                    required
                    onChange={(event) => {
                      setCustomerPhone(event.target.value);
                      setCustomerPhoneError(null);
                    }}
                  />
                  <small className={customerPhoneError ? "field-hint error" : "field-hint"}>
                    {customerPhoneError ??
                      "Подойдут +7 999 123-45-67, 8 999 123-45-67 или 9991234567."}
                  </small>
                </label>
                <label>
                  <span>Адрес (обязательно)</span>
                  <input
                    type="text"
                    autoComplete="street-address"
                    placeholder="Улица, дом, квартира"
                    value={deliveryAddress}
                    required
                    onChange={(event) => setDeliveryAddress(event.target.value)}
                  />
                </label>
                <div className="payment-method-field">
                  <span>Способ оплаты (обязательно)</span>
                  <div className="segmented-control" role="group" aria-label="Способ оплаты">
                    {(Object.keys(PAYMENT_METHOD_LABELS) as PaymentMethod[]).map((method) => (
                      <button
                        type="button"
                        key={method}
                        data-active={paymentMethod === method ? "true" : undefined}
                        onClick={() => setPaymentMethod(method)}
                      >
                        {PAYMENT_METHOD_LABELS[method]}
                      </button>
                    ))}
                  </div>
                  <small className="field-hint">{PAYMENT_METHOD_HINTS[paymentMethod]}</small>
                </div>
                <label>
                  <span>Комментарий (необязательно)</span>
                  <textarea
                    rows={3}
                    placeholder="Время доставки, пожелания"
                    value={orderComment}
                    onChange={(event) => setOrderComment(event.target.value)}
                  />
                </label>

                <button className="primary-button" type="submit" disabled={isCreatingOrder || !storeIsOpen}>
                  {isCreatingOrder ? <LoaderCircle size={18} aria-hidden="true" /> : <Send size={18} aria-hidden="true" />}
                  {isCreatingOrder ? "Оформляю" : storeIsOpen ? "Оформить заказ" : "Магазин закрыт"}
                </button>
              </form>
            </section>
          )}
        </>
      )}

      {currentPage === "order" && createdOrder && (
        <section className="order-panel" aria-label="Created order">
          <div className="cart-header">
            <div>
              <h2>Заказ {createdOrder.order_number}</h2>
              <p>Статус: {createdOrder.status}</p>
            </div>
            <button
              type="button"
              onClick={handleRefreshOrder}
              disabled={isRefreshingOrder}
              aria-label="Обновить статус заказа"
            >
              {isRefreshingOrder ? <LoaderCircle size={18} aria-hidden="true" /> : <RefreshCw size={18} aria-hidden="true" />}
            </button>
          </div>

          <div className="order-summary">
            <div>
              <span>Сумма</span>
              <strong>{formatPrice(createdOrder.total_price)} ₽</strong>
            </div>
            <div>
              <span>Телефон</span>
              <strong>{createdOrder.customer_phone}</strong>
            </div>
            <div>
              <span>Адрес</span>
              <strong>{createdOrder.address}</strong>
            </div>
            <div>
              <span>Оплата</span>
              <strong>{getPaymentMethodLabel(createdOrder.payment_method)}</strong>
            </div>
          </div>

          {!isTerminalOrderStatus(createdOrderStatus) && (
            <div className="payment-method-card">
              <div>
                <strong>Способ оплаты</strong>
                <span>{PAYMENT_METHOD_HINTS[createdOrderPaymentMethod]}</span>
              </div>
              <div className="segmented-control" role="group" aria-label="Изменить способ оплаты">
                {(Object.keys(PAYMENT_METHOD_LABELS) as PaymentMethod[]).map((method) => (
                  <button
                    type="button"
                    key={method}
                    data-active={createdOrderPaymentMethod === method ? "true" : undefined}
                    disabled={isUpdatingPaymentMethod}
                    onClick={() => handleChangeOrderPaymentMethod(method)}
                  >
                    {PAYMENT_METHOD_LABELS[method]}
                  </button>
                ))}
              </div>
            </div>
          )}

          <div className="status-flow" aria-label="Order status flow">
            <span data-active="true">Создан</span>
            <span data-active={isOrderConfirmed(createdOrderStatus) ? "true" : undefined}>Подтвержден</span>
            <span data-active={isOrderConfirmed(createdOrderStatus) ? "true" : undefined}>Оплата</span>
            <span data-active={createdOrderStatus === "completed" ? "true" : undefined}>Завершен</span>
          </div>

          {createdOrderStatus === "new" && (
            <div className="pre-delivery-order-actions">
              <div className="waiting-box">
                <div className="waiting-icon">
                  <Clock3 size={24} aria-hidden="true" />
                </div>
                <div>
                  <h3>Ожидаем подтверждения</h3>
                  <p>Оператор проверит наличие и состав заказа. После подтверждения здесь появится QR для оплаты.</p>
                </div>
              </div>
              <button
                className="danger-button"
                type="button"
                onClick={handleCancelOrder}
                disabled={isDeletingOrder}
              >
                {isDeletingOrder ? <LoaderCircle size={18} aria-hidden="true" /> : <Trash2 size={18} aria-hidden="true" />}
                {isDeletingOrder ? "Отменяю" : "Отменить заказ"}
              </button>
            </div>
          )}

          {shouldShowCashPaymentInfo && (
            <div className="waiting-box success">
              <div className="waiting-icon">
                <BadgeCheck size={24} aria-hidden="true" />
              </div>
              <div>
                <h3>Оплата наличными</h3>
                <p>Заказ подтвержден. Подготовьте оплату наличными при получении.</p>
              </div>
            </div>
          )}

          {shouldShowPaymentQr && (
            <div className="payment-box">
              <img
                src={getPaymentQrUrl(createdOrder.updated_at ?? `${createdOrder.id}-${createdOrder.status}`)}
                alt="QR код оплаты"
              />
              <div>
                <h3>QR для оплаты</h3>
                <p>Заказ подтвержден оператором. Отсканируй QR, чтобы перейти к оплате.</p>
              </div>
            </div>
          )}

          {shouldShowFinalOrderState && (
            <div className="waiting-box success">
              <div className="waiting-icon">
                <BadgeCheck size={24} aria-hidden="true" />
              </div>
              <div>
                <h3>{createdOrderStatus === "completed" ? "Заказ завершен" : "Заказ отменен"}</h3>
                <p>
                  {createdOrderStatus === "completed"
                    ? "Спасибо за заказ. Новый заказ можно оформить из меню."
                    : "Этот заказ больше нельзя изменить."}
                </p>
              </div>
            </div>
          )}
        </section>
      )}

      {currentPage === "order" && !createdOrder && (
        <section className="order-panel" aria-label="No active order">
          <div className="cart-header">
            <div>
              <h2>Активного заказа нет</h2>
              <p>Соберите корзину и оформите заказ</p>
            </div>
            <Clock3 size={22} aria-hidden="true" />
          </div>
          <button className="primary-button" type="button" onClick={() => setCurrentPage("catalog")}>
            Открыть меню
          </button>
        </section>
      )}

      {isProductImageOpen && selectedProduct && (
        <div className="image-viewer" role="dialog" aria-modal="true" aria-label={`Фото ${selectedProduct.name}`}>
          <button type="button" onClick={() => setIsProductImageOpen(false)} aria-label="Закрыть фото">
            <X size={22} aria-hidden="true" />
          </button>
          <img src={getProductImage(selectedProduct)} alt={selectedProduct.name} />
        </div>
      )}
    </main>
  );
}
