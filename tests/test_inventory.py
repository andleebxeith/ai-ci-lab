import pytest
from app.inventory import add_stock, low_stock, remove_stock


@pytest.mark.core
def test_add_new_item():
    assert add_stock({}, "pen", 5) == {"pen": 5}


@pytest.mark.core
def test_add_existing_item():
    stock = {"pen": 5}
    add_stock(stock, "pen", 3)
    assert stock["pen"] == 8


@pytest.mark.core
def test_remove_stock_reduces_quantity():
    stock = {"pen": 5}
    remove_stock(stock, "pen", 2)
    assert stock["pen"] == 3


def test_remove_more_than_held_raises():
    with pytest.raises(ValueError):
        remove_stock({"pen": 1}, "pen", 2)


def test_remove_unknown_item_raises():
    with pytest.raises(ValueError):
        remove_stock({}, "ghost", 1)


def test_low_stock_lists_items_at_or_below_threshold():
    stock = {"pen": 2, "book": 10, "ink": 5}
    assert low_stock(stock, 5) == ["ink", "pen"]


def test_add_non_positive_qty_raises():
    with pytest.raises(ValueError):
        add_stock({}, "pen", 0)
