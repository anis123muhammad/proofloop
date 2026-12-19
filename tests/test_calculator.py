from backend.app.tools.calculator import line_total, subtotal, margin_percent, usd_to_pkr
def test_calculator():
    assert line_total(2, 5) == 10; assert subtotal([{"total": 10}, {"total": 2}]) == 12; assert margin_percent(120, 100) == 100/6; assert usd_to_pkr(2, 280) == 560
