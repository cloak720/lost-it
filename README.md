# 📦 Lost-It: Campus Lost & Found Office

Lost-It is a full-stack web app that helps students get lost things back, built as a **campus Lost & Found Office**:

- **📦 The Found Room.** Found items are sorted into **3D cardboard boxes**, one per category. Hover a box and its flaps lift while the items peek out. Click it to open the box and browse a catalogue of everything inside.
- **📜 The Wanted Board.** Lost items become **bounty-style WANTED posters** nailed to a wooden wall, with a **reward**.
- **🔎 Smart matching** links posters to boxed items automatically, and people **message each other** inside the app.
- **★ Admins** moderate posts, block users, manage categories and places, and see dashboard charts.
- **☀️ / 🌙 Day & Night themes.** One click swaps the whole palette: a sunny notebook-paper look by day, an indigo late-night-library look by night (the Found Room's bulb even switches on).

**Tech stack:** Python · Flask (REST API) · MySQL · React (Vite) · pure CSS 3D (no 3D libraries)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/cloak720/lost-it?quickstart=1)

Click the button to run the **whole app** (Flask + MySQL + React) in your browser. Nothing to install. See **Run it in GitHub Codespaces** below.

---

## ✨ Features

| Feature | What it does |
|---|---|
| 🔐 Accounts & roles | Sign up / log in, passwords hashed with Werkzeug, JWT tokens, two roles: **user** and **admin** |
| 🔑 Forgot password | A 6-digit code is emailed (stored hashed, expires in 15 min, 5 tries, 1 email a minute), then you set a new password and are logged in |
| 📦 Found Room | Category boxes built from 6 CSS faces; flaps animate open; a catalogue per box with search and filters |
| 📜 Wanted Board | Parchment bounty posters with photo, last-seen place, date and reward |
| 📝 Report form | Live preview of your poster or claim tag as you type, plus optional photo upload |
| 🤝 Smart matching | Scores lost ↔ found items by category, place, date and shared keywords |
| 💬 Messaging | Contact the finder or owner without sharing phone numbers, with an unread badge |
| ✅ Case closed | Owners (or admins) mark items returned, and they get a RECOVERED / CLAIMED stamp |
| ★ Admin desk | Stats, charts by category and location, block/unblock users, promote admins, moderate items, manage categories and places |
| ☀️🌙 Themes | Day/Night toggle with its own colour palette for each mode, remembered per browser; follows the device setting on first visit |
| 📱 Mobile | App-style bottom tab bar on phones |

### Roles

| | User | Admin |
|---|:---:|:---:|
| Post, browse, search, see matches, message | ✅ | ✅ |
| Close / delete **own** items | ✅ | ✅ |
| Close / delete **any** item | ❌ | ✅ |
| Block / unblock users, make admins | ❌ | ✅ |
| Add / delete categories and places | ❌ | ✅ |
| Admin dashboard | ❌ | ✅ |
| Read other people's messages | ❌ | ❌ (privacy) |

Roles are enforced in the backend with two custom Python decorators in [`backend/auth_utils.py`](backend/auth_utils.py):

```python
@bp.post("")
@user_required          # logged in AND not blocked
def create_item(): ...

@bp.get("/stats")
@admin_required         # logged in, not blocked, AND role == 'admin'
def dashboard(): ...
```

The role and blocked status are read **from the database on every request**, so blocking someone takes effect immediately, even if they're already logged in.

### How matching works

For every item, Lost-It looks at open items of the **opposite type** in the **same category** within 30 days, then scores them:

| Rule | Points |
|---|---|
| Same category (required) | 40 |
| Same location | 30 |
| Shared keywords in title/description | up to 20 (7 per word) |
| Dates within 3 days / 7 days | 10 / 5 |

Items scoring **50 or more** are shown, best first, with the reasons listed. See [`backend/routes/matching.py`](backend/routes/matching.py).

---

## 🏗️ Architecture

```mermaid
flowchart LR
    U[Browser<br/>React app] -- "fetch /api/... (JSON + JWT)" --> F[Flask REST API]
    F -- "@user_required / @admin_required" --> F
    F -- "SQL via PyMySQL" --> D[(MySQL<br/>lost_it)]
    F -- "save / serve" --> I[/uploads folder<br/>item photos/]
```

## 🗄️ Database design (ER diagram)

```mermaid
erDiagram
    USERS ||--o{ ITEMS : posts
    CATEGORIES ||--o{ ITEMS : groups
    LOCATIONS ||--o{ ITEMS : "lost/found at"
    ITEMS ||--o{ MESSAGES : "is about"
    USERS ||--o{ MESSAGES : sends
    USERS ||--o{ MESSAGES : receives

    USERS {
        int id PK
        varchar name
        varchar email UK
        varchar password_hash
        varchar phone
        enum role "user | admin"
        boolean is_active
        timestamp created_at
    }
    CATEGORIES {
        int id PK
        varchar name UK
        varchar icon
    }
    LOCATIONS {
        int id PK
        varchar name UK
    }
    ITEMS {
        int id PK
        int user_id FK
        enum type "lost | found"
        varchar title
        text description
        int category_id FK
        int location_id FK
        date item_date
        varchar image
        varchar reward
        enum status "open | resolved"
        timestamp created_at
    }
    MESSAGES {
        int id PK
        int item_id FK
        int sender_id FK
        int receiver_id FK
        text body
        boolean is_read
        timestamp created_at
    }
```

Full SQL: [`backend/schema.sql`](backend/schema.sql)

---

## 📁 Project structure

```
lost-it/
├── backend/                 Flask + MySQL API (Python)
│   ├── app.py               App setup, blueprints, image serving
│   ├── config.py            Settings loaded from .env
│   ├── db.py                MySQL connection + query helpers
│   ├── auth_utils.py        @user_required / @admin_required decorators
│   ├── mailer.py            Sends emails (or prints them in dev mode)
│   ├── schema.sql           Tables + categories/locations
│   ├── init_db.py           Creates the database from schema.sql
│   ├── seed.py              Demo students, items, messages + the admin from .env
│   ├── make_admin.py        Promote an account to admin
│   ├── routes/
│   │   ├── auth.py          /api/auth      register, login, me
│   │   ├── items.py         /api/items     browse, post, matches, resolve, delete
│   │   ├── matching.py      Match-scoring logic
│   │   ├── messages.py      /api/messages  private chat
│   │   ├── meta.py          /api/meta, /api/stats, /api/found-room
│   │   └── admin.py         /api/admin     dashboard, users, categories, places
│   └── uploads/             Uploaded photos
└── frontend/                React (Vite)
    └── src/
        ├── api.js           fetch wrapper (adds JWT token)
        ├── AuthContext.jsx  Logged-in user state
        ├── confetti.js      🎉 when an item is marked returned
        ├── components/      CrateBox (3D box), WantedPoster, FoundCard, MatchBadge,
        │                    Navbar, ThemeToggle, PageHeader
        ├── pages/           Home, FoundRoom, FoundBox, WantedBoard, ItemDetail,
        │                    PostItem, MyItems, Messages, Admin, Login, Register
        └── styles/
            ├── tokens.css   fonts, spacing, and the Day + Night colour themes
            ├── base.css     buttons, form fields, chips, stamps
            ├── layout.css   top bar, mobile tab bar, page headers, scenes, footer
            ├── home.css     home page
            ├── crate.css    the 3D cardboard box
            ├── poster.css   the WANTED poster
            ├── cards.css    found-item cards + match badges
            ├── pages.css    item page, report form, login pass, chat
            └── admin.css    admin desk + charts
```

---

## 📧 Forgot-password emails

Out of the box Lost-It runs in **dev mode**: the reset email (with its 6-digit code) is printed in the **backend terminal** instead of being sent. That works for demos.

To send real emails, fill in the `SMTP_*` settings in `backend/.env` (see `.env.example`). With Gmail, turn on 2-Step Verification, create an **App Password** at https://myaccount.google.com/apppasswords, and use that, not your normal Gmail password. Restart the backend after editing `.env`.

**Port 5000 already taken?** Put `PORT=5050` in `backend/.env` and `API_PORT=5050` in `frontend/.env.local`.

## ☁️ Run it in GitHub Codespaces (no install)

1. On the repo page click **Code → Codespaces → Create codespace on main** (or the button at the top of this README).
2. Wait 2–4 minutes the first time. The Codespace installs Python, Node and MySQL, creates the database and loads the demo data ([`.devcontainer/setup.sh`](.devcontainer/setup.sh)).
3. Flask and React start by themselves in two terminals, and the site opens on **port 5173**.
4. **To share it:** open the **Ports** tab, right-click port **5173** → **Port Visibility → Public**, and copy the link.

The Codespace stops itself after about 30 minutes of inactivity. Reopen it from the **Code → Codespaces** menu and everything is still there.

**Admin password in Codespaces:** add a Codespaces secret named `ADMIN_PASSWORD` (GitHub **Settings → Codespaces → Secrets**, allowed for this repo) *before* creating the Codespace. If you don't, a random admin password is generated. It's printed at the end of the creation log and saved in `backend/.env` inside the Codespace.

## 🚀 Running it locally

**You need:** Python 3.10+, Node.js 18+, MySQL 8 running locally.

### 1. Backend (Flask)

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt

copy .env.example .env          # macOS/Linux: cp .env.example .env
# open .env and set your MySQL password (and port, if it isn't 3306),
# plus ADMIN_NAME / ADMIN_EMAIL / ADMIN_PASSWORD for the admin account

python init_db.py               # creates the lost_it database and tables
python seed.py                  # adds demo students + creates the admin from .env
python app.py                   # API runs on http://localhost:5000
```

### 2. Frontend (React)

In a second terminal:

```bash
cd frontend
npm install
npm run dev                     # open http://localhost:5173
```

The React dev server forwards `/api` and `/uploads` to Flask, so both run together without extra setup.

### Demo accounts (after `seed.py`)

| Name | Email | Password | Role |
|---|---|---|---|
| admin1 | admin1@campus.edu | *whatever `ADMIN_PASSWORD` is in your `.env`* | **admin** |
| Asha Menon | asha@campus.edu | demo1234 | user |
| Rahul Nair | rahul@campus.edu | demo1234 | user |
| Fathima K | fathima@campus.edu | demo1234 | user |
| Arjun Das | arjun@campus.edu | demo1234 | user |

The admin password lives only in `.env`, which is git-ignored, so it never ends up on GitHub. Change it in `.env` and run `python seed.py` again to update it.
To make any other account an admin: `python make_admin.py someone@campus.edu`

**Try this:** open the **Found Room** and click the *Electronics* box. Then log in as Asha (the login page has a "Fill in a demo student" button), open the *Black JBL wireless earphones* poster, and scroll to **Possible sightings**. Rahul's found earbuds are a 100% match. Flip the ☀️/🌙 switch in the top bar to see both themes.

---

## 🔌 API reference

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/api/auth/register` | public | Create account → token |
| POST | `/api/auth/login` | public | Log in → token (blocked users refused) |
| GET | `/api/auth/me` | user | Current user |
| POST | `/api/auth/forgot` | public | Email a 6-digit reset code `{email}` |
| POST | `/api/auth/reset` | public | `{email, code, password}` → new password + token |
| GET | `/api/items?type=&category=&location=&q=&status=` | public | Browse / search items |
| POST | `/api/items` | user | Report item (multipart, optional `image`, `reward`) |
| GET | `/api/items/mine` | user | My items |
| GET | `/api/items/<id>` | public | Item details |
| GET | `/api/items/<id>/matches` | public | Suggested matches with score and reasons |
| PATCH | `/api/items/<id>/status` | owner / admin | `{"status": "resolved" \| "open"}` |
| DELETE | `/api/items/<id>` | owner / admin | Delete item |
| GET | `/api/found-room` | public | Boxes per category with counts and previews |
| GET | `/api/meta` · `/api/stats` | public | Categories, places, home page counts |
| GET | `/api/messages` | user | My conversations |
| POST | `/api/messages` | user | Send `{item_id, body, receiver_id?}` |
| POST | `/api/messages/read` | user | Mark a chat as read |
| GET | `/api/messages/unread-count` | user | Unread badge count |
| GET | `/api/admin/stats` | admin | Totals, by-category and hotspot data |
| GET | `/api/admin/users` | admin | All users with item counts |
| PATCH | `/api/admin/users/<id>` | admin | `{"is_active": false}` or `{"role": "admin"}` |
| POST | `/api/admin/categories` · `/api/admin/locations` | admin | Add a category / place |
| DELETE | `/api/admin/categories/<id>` · `/api/admin/locations/<id>` | admin | Delete one that is unused |

---

## 🔮 Future scope

- Email notifications when a new match appears
- Image-based matching
- QR-code stickers for valuables
- Mobile app

## 📄 License

[MIT](LICENSE)
