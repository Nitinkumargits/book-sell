# BookCycle - Local Setup and Cart Feature

## Prerequisites
- Python 3.11+ (tested on Windows)
- PowerShell (for the commands below)

## 1) Setup
`ash
# From project root
python -m venv .venv
./.venv/Scripts/python -m pip install --upgrade pip setuptools wheel
./.venv/Scripts/pip install flask flask_sqlalchemy python-dotenv boto3 psycopg2-binary
`

Create .env in project root:
`env
SECRET_KEY=dev-secret-key
DATABASE_URL=sqlite:///instance/local.db
UPLOAD_FOLDER=uploads
# AWS (optional for local)
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_DEFAULT_REGION=
S3_BUCKET=
`

## 2) Run the app
`ash
./.venv/Scripts/python app.py
`
The server runs at:
- http://127.0.0.1:5000

On first run the database is initialized; a demo user may be seeded if the DB is empty.

Demo login:
- Email: demo@example.com
- Password: Passw0rd!

## 3) Cart Feature
This project includes a session-based cart implementation.

### Backend endpoints
- POST /cart/add — Add item to cart
  - Body (JSON or form): { id, title, price, qty? }
  - Returns: { ok, count, total }
- POST /cart/remove — Remove an item by id
  - Body: { id }
  - Returns: { ok, count, total }
- POST /cart/clear — Clear all items
  - Returns: { ok, count: 0, total: 0 }
- GET /cart/data — Current cart snapshot
  - Returns: { ok, items: [{ id, title, price, qty }], count, total }
- GET /cart — Cart page (requires login)

Implemented in app.py (helpers + routes).

### Frontend wiring
- Global handler to add to cart appended in static/scripts.js.
  - Binds click on any link/button with class .add-to-cart and data attributes:
    - data-id, data-title, data-price
  - Example button (already present in templates/index.html):
    `html
    <a href="#" class="btn btn-primary add-to-cart" data-id="2" data-title="Organic Chemistry" data-price="32.99">Add to Cart</a>
    `
- Cart page renderer: static/js/cart.js (loaded by templates/cart.html).
  - Fetches /cart/data, renders rows, updates subtotal/total, and handles Remove.

### Files touched
- app.py:
  - Optional AWS S3 initialization
  - DB initialization logs and Windows-safe output
  - Session cart helpers and routes: /cart/add, /cart/remove, /cart/clear, /cart/data
- config.py:
  - Resolves relative SQLite path to absolute
- static/scripts.js:
  - Appended sitewide .add-to-cart handler
- static/js/cart.js:
  - New file to render the cart page
- static/js/auth.js:
  - Minimal script to avoid 404s on auth pages

## 4) Common issues
- Boto3 import error: use the venv interpreter (./.venv/Scripts/python app.py) or install boto3.
- SQLite "unable to open database file": ensure .env uses sqlite:///instance/local.db; the app ensures the instance directory exists.
- Browser console "Unchecked runtime.lastError": usually caused by extensions; try Incognito.

## 5) Development notes
- Debug mode is enabled. Do not use this server in production.
- Database tables are created automatically on startup.