from pricing import price_order


def make_receipt(order_id, lines, discount_cents, shipping_cents, free_shipping_cents):
    """Build a receipt by delegating pricing to the existing tested API."""
    raise NotImplementedError("Implement the receipt consumer")
