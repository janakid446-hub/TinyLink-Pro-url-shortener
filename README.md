# 🔗 TinyLink Pro

### Modern • Secure • Analytics-Driven URL Shortening

TinyLink Pro is a full-stack URL shortening platform designed to turn long, difficult-to-share URLs into clean, memorable short links — while providing powerful link management, click analytics, QR code generation, expiry controls, and a responsive modern dashboard.

Built with **Python Flask, SQLAlchemy, HTML5, CSS3 and Vanilla JavaScript**, TinyLink Pro combines a lightweight frontend with a structured backend API and persistent database storage.

---

## ✨ Why TinyLink Pro?

Sharing long URLs can be inconvenient, difficult to remember, and visually cluttered.

TinyLink Pro provides a simple workflow:

**Paste → Customize → Shorten → Share → Track**

Whether you need a quick shareable link or want to monitor how your links perform, TinyLink Pro brings the essential URL management tools into one clean interface.

---

## 🚀 Features

### 🔗 Smart URL Shortening

* Create short links from HTTP and HTTPS URLs
* Secure random short-code generation
* Collision checking before saving
* Duplicate destination detection
* Automatically reuse active short links
* Optional custom aliases
* Alias validation and reserved-route protection

### ⏳ Link Expiration

Choose how long a short link should remain active:

* `1 Day`
* `7 Days`
* `30 Days`
* `Never`

Expired links are automatically detected when accessed.

### 📊 Analytics Dashboard

Monitor your shortened links through a dedicated dashboard featuring:

* Total links
* Total clicks
* Clicks today
* Most popular link
* Individual click counts
* Last-click timestamps
* 14-day click analytics
* Interactive Chart.js visualization

### 🔎 Search & Sorting

Easily manage your links with:

* URL search
* Short-code search
* Newest-first sorting
* Oldest-first sorting
* Most-clicked sorting

### 📱 QR Code Generation

Every shortened URL can also be converted into a QR code.

Supported options include:

* PNG QR codes
* SVG QR codes
* QR code downloads
* Native device sharing
* Dedicated QR code page

### 🎨 Modern User Experience

* Responsive mobile-first design
* Desktop and mobile layouts
* Persistent dark mode
* Local theme preference storage
* Glass-style interface
* Animated statistics
* Toast notifications
* Touch-friendly controls
* Responsive data tables
* Accessible navigation and ARIA support

### 🛡️ Security & Reliability

TinyLink Pro includes several backend safeguards:

* Request rate limiting
* Secure random URL generation
* URL normalization and validation
* Private/local network URL blocking
* Credential-containing URL rejection
* Reserved alias protection
* CORS configuration
* Security response headers
* Structured JSON error responses
* API cache-control headers

---

## 📸 Application Preview

### 🏠 Home Page

![TinyLink Pro Home](screenshots/home.png)

### 📊 Analytics Dashboard

![TinyLink Pro Dashboard](screenshots/dashboard.png)

### 📱 QR Code Generator

![TinyLink Pro QR Code](screenshots/qr-code.png)

### 🌙 Dark Mode

![TinyLink Pro Dark Mode](screenshots/dark-mode.png)

---

## 🌐 Live Demo

🚀 **Try TinyLink Pro:**  
👉 [**Launch TinyLink Pro**] https://tinylink-pro-url-shortener.onrender.com

> The application is deployed using Render and runs as a Flask WSGI application.

---

## 🧰 Tech Stack

| Layer             | Technologies                                 |
| ----------------- | -------------------------------------------- |
| Frontend          | HTML5, CSS3, Vanilla JavaScript              |
| UI                | Responsive CSS, Font Awesome, Google Fonts   |
| Charts            | Chart.js                                     |
| Backend           | Python, Flask                                |
| ORM               | Flask-SQLAlchemy                             |
| Database          | SQLite / PostgreSQL-compatible configuration |
| API               | REST-style Flask API                         |
| Security          | Flask-Limiter, CORS, URL validation          |
| QR Generation     | Python `qrcode`                              |
| Production Server | Gunicorn                                     |
| Deployment        | Render-compatible WSGI deployment            |

---

## 🏗️ Architecture

```text
┌──────────────────────────────────────────────┐
│                  TinyLink Pro                │
├──────────────────────────────────────────────┤
│                                              │
│              Responsive Frontend             │
│         HTML • CSS • Vanilla JavaScript      │
│                       │                      │
│                       ▼                      │
│                Flask REST API                │
│                       │                      │
│          ┌────────────┼────────────┐         │
│          ▼            ▼            ▼         │
│       URL Logic    Analytics    QR Service   │
│          │            │            │         │
│          └────────────┼────────────┘         │
│                       ▼                      │
│                SQLAlchemy ORM                │
│                       │                      │
│                       ▼                      │
│              SQLite / PostgreSQL             │
│                                              │
└──────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```text
tinylink-pro/
│
├── backend/
│   ├── models/
│   │   └── url.py
│   ├── routes/
│   │   ├── api.py
│   │   └── redirects.py
│   ├── services/
│   │   ├── qr_service.py
│   │   └── url_service.py
│   ├── utils/
│   │   ├── urls.py
│   │   └── validators.py
│   ├── app.py
│   ├── config.py
│   └── extensions.py
│
├── frontend/
│   ├── assets/
│   ├── css/
│   │   └── styles.css
│   ├── js/
│   │   └── app.js
│   └── pages/
│       ├── index.html
│       ├── dashboard.html
│       └── qr.html
│
├── .gitignore
├── Procfile
├── requirements.txt
├── README.md
└── wsgi.py
```

---

## ⚙️ Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/janakid446-hub/TinyLink-Pro-url-shortener.git
cd tinylink-pro
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

**Windows**

```bash
.venv\Scripts\activate
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Start the application

```bash
python wsgi.py
```

Open the local application in your browser using the URL shown by Flask.

The database is created automatically on first startup.

---

## 🔐 Environment Variables

For production deployment, configure the following environment variables:

```env
SECRET_KEY=your-secure-secret-key
BASE_URL=https://your-domain.com
DATABASE_URL=your-database-url
CORS_ORIGINS=https://your-frontend-domain.com
RATELIMIT_STORAGE_URI=memory://
```

Optional development setting:

```env
ALLOW_PRIVATE_URLS=1
```

> ⚠️ Never commit `.env` files, secrets, production credentials, or local database files to GitHub.

---

## 🔌 API Reference

### Create Short URL

```http
POST /api/shorten
```

Example request:

```json
{
  "url": "https://example.com",
  "custom_alias": "example",
  "expiry": "7d"
}
```

Supported expiry values:

```text
1d
7d
30d
never
```

---

### List URLs

```http
GET /api/urls
```

Optional parameters:

```text
search
sort
limit
```

Supported sorting:

```text
newest
oldest
clicks
```

---

### Get a Short URL

```http
GET /api/urls/<short_code>
```

---

### Delete a Short URL

```http
DELETE /api/urls/<short_code>
```

---

### Generate QR Code

```http
GET /api/qr/<short_code>
```

PNG:

```text
/api/qr/<short_code>?format=png
```

SVG:

```text
/api/qr/<short_code>?format=svg
```

Download:

```text
/api/qr/<short_code>?format=png&download=1
```

---

### Health Check

```http
GET /health
```

Example response:

```json
{
  "status": "ok",
  "service": "TinyLink Pro"
}
```

---

## 🛡️ Security Considerations

TinyLink Pro validates destination URLs before creating short links.

The application blocks:

* Invalid URLs
* Embedded username/password credentials
* Localhost destinations
* Private IP addresses
* Loopback addresses
* Link-local addresses
* Multicast/reserved addresses
* Reserved application aliases

URL creation is also rate-limited to help reduce abuse.

---

## 📱 Responsive Design

TinyLink Pro is designed for a wide range of screen sizes:

```text
📱 320px   Mobile
📱 375px   Mobile
📱 425px   Large Mobile
📟 768px   Tablet
💻 1024px  Laptop
🖥️ 1440px+ Desktop
```

The dashboard adapts its link table for smaller screens while maintaining touch-friendly controls and readable content.

---

## 🌙 Dark Mode

TinyLink Pro includes a persistent dark mode powered by browser `localStorage`.

The application automatically considers the user's system theme on first visit and remembers manual theme changes.

---

## 📈 Analytics

The dashboard provides a visual overview of link performance.

Tracked metrics include:

* Total links created
* Total clicks
* Clicks today
* Most popular short link
* Individual click counts
* Last click timestamp
* Recent 14-day click activity

---

## 🚀 Deployment

TinyLink Pro is structured as a Flask WSGI application and includes a production Gunicorn configuration.

The included `Procfile` contains:

```text
web: gunicorn wsgi:app
```

For production deployment, configure:

```text
SECRET_KEY
BASE_URL
DATABASE_URL
CORS_ORIGINS
```

For demo-scale deployments, SQLite can be used. For persistent production workloads, a managed PostgreSQL database is recommended.

---

## 🧪 Development Notes

The project automatically creates its database tables through SQLAlchemy when the Flask application starts.

For local development:

```bash
python wsgi.py
```

For production-style execution:

```bash
gunicorn wsgi:app
```

---

## 🎯 Future Improvements

Potential extensions for future versions include:

* 👤 User authentication
* 🔐 Private link management
* 🌍 Geographic click analytics
* 📊 Advanced analytics filters
* 📅 Custom expiration dates
* 📥 CSV analytics export
* 🔔 Expiry notifications
* 🗄️ Redis-backed rate limiting
* 🐘 Managed PostgreSQL deployment
* 📈 Extended analytics dashboards
* 🔗 Bulk URL shortening
* 👥 Team-based link management

---

## 💡 What This Project Demonstrates

TinyLink Pro demonstrates practical full-stack development concepts including:

* REST API design
* Flask application architecture
* SQLAlchemy database modeling
* CRUD operations
* URL validation
* Secure random token generation
* Rate limiting
* QR code generation
* Analytics aggregation
* Responsive frontend development
* Client-side state persistence
* Error handling
* Production configuration
* WSGI deployment

---

## 👩‍💻 Author

**Janaki**

B.Tech — Artificial Intelligence and Data Science

---

## ⭐ Support

If you find TinyLink Pro useful or interesting, consider giving the repository a ⭐ on GitHub.

---

### 🔗 TinyLink Pro

**Short links. Smarter sharing. Better insights.**
