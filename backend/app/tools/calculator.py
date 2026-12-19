def line_total(q, p): return q * p
def subtotal(items): return sum(i["total"] if isinstance(i, dict) else i.total for i in items)
def margin_percent(price, cost): return ((price - cost) * 100 / price) if price else 0
def usd_to_pkr(amount, rate): return amount * rate
