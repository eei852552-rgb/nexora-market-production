from pathlib import Path
import sys

app_path = Path("app.js")
if not app_path.is_file():
    print("FAIL: app.js is missing")
    sys.exit(1)

app = app_path.read_text(encoding="utf-8")
checkout_start = app.find("function openCheckout()")
checkout_end = app.find("function bind()", checkout_start)
orders_start = app.find("function ordersView()")
orders_end = app.find("function wishlistView()", orders_start)

if min(checkout_start, checkout_end, orders_start, orders_end) < 0:
    print("FAIL: COD checkout or order-history function boundary not found")
    sys.exit(1)

checkout = app[checkout_start:checkout_end]
orders = app[orders_start:orders_end]

checks = {
    "checkout stores unresolved request IDs in localStorage": (
        "localStorage.getItem(requestStorageKey)" in checkout
        and "localStorage.setItem(requestStorageKey, requestId)" in checkout
        and "localStorage.removeItem(requestStorageKey)" in checkout
    ),
    "checkout does not rely on tab-scoped sessionStorage": "sessionStorage" not in checkout,
    "changed delivery details are explicitly described as not applied on replay": (
        "edits in this retry were not applied" in checkout
    ),
    "order history renders the saved delivery snapshot": (
        "orderShippingSummary(order)" in orders and "order.shipping_note" in app
    ),
    "delivery fields are HTML-escaped before rendering": (
        ".map(value => esc(value.trim()))" in app
    ),
}

failed = [name for name, passed in checks.items() if not passed]
for name, passed in checks.items():
    print(f'{"PASS" if passed else "FAIL"}: {name}')

if failed:
    sys.exit(1)
