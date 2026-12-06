import pytest
from app.orders import order_total, parse_orders

SAMPLE = ["1,pen,10,1.50", "2,book,2,12.00"]


@pytest.mark.core
def test_parse_orders():
    orders = parse_orders(SAMPLE)
    assert len(orders) == 2
    assert orders[0] == {"id": 1, "item": "pen", "qty": 10, "price": 1.5}
    assert isinstance(orders[1]["price"], float)


@pytest.mark.core
def test_order_total():
    first = parse_orders(SAMPLE)[0]
    assert order_total(first) == 15.0


def test_bad_line_raises():
    with pytest.raises(ValueError):
        parse_orders(["not,enough"])
# small note
