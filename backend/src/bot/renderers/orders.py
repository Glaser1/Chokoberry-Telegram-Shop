from html import escape

from src.bot.utils import (
    format_datetime,
    format_price,
    get_payment_method_label,
    get_status_label,
)
from src.domain.entities import Order


def render_admin_order_details(order: Order) -> str:
    items_lines = []

    for index, item in enumerate(order.items, start=1):
        item_total = item.unit_price * item.amount
        items_lines.append(
            f"{index}. <b>{escape(item.product_name)}</b>\n"
            f"   {item.amount} × {format_price(item.unit_price)} = <b>{format_price(item_total)}</b>"
        )

    items_text = "\n".join(items_lines) if items_lines else "Позиции отсутствуют"
    comment_text = (
        f"\n💬 <b>Комментарий:</b>\n{escape(order.comment)}\n" if order.comment else ""
    )

    return "\n\n".join(
        [
            f"🍓 <b>Заказ №{escape(order.order_number or str(order.id))}</b>",
            f"📌 <b>Статус:</b> {get_status_label(order.status)}\n"
            f"💳 <b>Оплата:</b> {get_payment_method_label(order.payment_method)}\n"
            f"🕒 <b>Создан:</b> {format_datetime(order.created_at)}",
            f"👤 <b>Клиент</b>\n{escape(order.customer_name)}\n☎️ <code>{escape(order.customer_phone)}</code>",
            f"📍 <b>Адрес доставки</b>\n{escape(order.address or 'не указан')}{comment_text}",
            "🧾 <b>Состав заказа</b>",
            items_text,
            f"💵 <b>Итого: {format_price(order.total_price)}</b>",
        ]
    )
