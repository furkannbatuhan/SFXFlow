<div align="center">

# SFXFlow

### Professional Audio Revision & Collaboration Platform

*An asynchronous, full-stack workflow system built for sound designers — enabling real-time audio feedback, hierarchical library management, and stage-based project tracking without being in the same room.*

---

[![Python](https://img.shields.io/badge/Python-3.14-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Django](https://img.shields.io/badge/Django-6.0.5-092E20?style=flat-square&logo=django&logoColor=white)](https://djangoproject.com)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.x-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white)](https://tailwindcss.com)
[![License](https://img.shields.io/badge/License-MIT-d4af37?style=flat-square)](LICENSE)

</div>

---

## Table of Contents

- [Overview](#overview)
- [Core Features](#core-features)
- [Tech Stack](#tech-stack)
- [Screenshots](#screenshots)
- [Project Structure](#project-structure)
- [Installation & Setup](#installation--setup)
- [Usage](#usage)
- [API Endpoints](#api-endpoints)

---

## Overview

**SFXFlow** is a full-stack web application designed for professional sound designers and audio teams who need a structured, asynchronous review pipeline. Instead of scattered emails and file dumps, SFXFlow centralizes every audio asset in a hierarchical library and moves each file through a three-stage approval Kanban board — from initial review through revision to final sign-off.

The platform's defining capability is its **synchronized feedback module**: collaborators can record voice notes that are mixed against the playing track in real time via the Web Audio API, capturing exact timestamps and audio context so that revision notes are always unambiguous.

---

## Core Features

### Synchronized Voice & Text Comment Module

Comments are anchored to the audio timeline, not just attached to a file. When a reviewer activates voice recording while a track is playing, the system:

1. Captures the **exact playback timestamp** and prefills it into the comment text field (e.g., `[01:23] -`).
2. Rewinds the track **5 seconds** so the recorded voice note always includes the musical context leading up to the anomaly.
3. Uses the **Web Audio API** to merge two sources — the microphone stream (`getUserMedia`) and the background audio track (`MediaElementSourceNode`) — into a single `MediaStreamDestination`. A `GainNode` ducks the background music to 20% during recording so both voices remain intelligible on playback.
4. Hands the merged `MediaStream` to the **MediaRecorder API**, which produces a `.webm` blob that is uploaded alongside the text comment in a single `multipart/form-data` fetch request.

Comments are rendered from server-side `<template>` tags embedded in each Kanban card and cloned into the detail modal on demand — no additional round-trips to the server needed to view existing feedback.

Soft-delete is implemented on the `Comment` model: deleted comments are flagged (`is_deleted`, `deleted_by`, `deleted_at`) and hidden from users while remaining available in the superuser audit log. Superusers can permanently purge the trash, which also deletes the associated voice note files from the filesystem.

### Relational Database — Dynamic Folder Architecture

The `Folder` model uses a **self-referential Foreign Key** (`parent = ForeignKey('self', null=True)`) to represent a folder tree of arbitrary depth. The `related_name='subfolders'` reverse accessor allows the entire tree to be reconstructed in Python from a flat query result.

```
Folder
 ├── parent_id → FK('self')  # null = root folder
 ├── subfolders              # reverse relation → child Folder rows
 └── files                  # reverse relation → AudioFile rows
```

The `dashboard_view` builds the full tree in **exactly two database queries**, regardless of depth or breadth:

- Query 1: fetch all `Folder` rows ordered by name.
- Query 2: aggregate direct file counts per `folder_id` with a single `COUNT` + `GROUP BY`.

A `children_map` (`defaultdict(list)`) is built in Python to map each `parent_id` to its direct children. A recursive `compute_total(folder_id)` function then walks the map to compute `total_file_count` for every node without issuing any additional queries. The result is flattened with a depth-annotated `flatten()` generator for direct use in the sidebar template.

Folder-scoped filtering works the same way: `get_descendant_ids()` collects every descendant folder ID from the in-memory map and passes them to the ORM as a single `__in` lookup — again, zero additional queries.

### Interactive Kanban Board

The board presents three workflow stages: **İncelenecek** (To Review) → **Revize Bekliyor** (Awaiting Revision) → **Tamamlandı** (Completed).

Each column is a `Sortable.js` instance sharing a common `group: 'kanban'`. Drag-and-drop is **disabled by default** and activated via a toggle switch, preventing accidental status changes while scrolling or interacting with card controls. When a card is dropped into a new column:

```js
// onEnd callback — fires after every successful cross-column drop
onEnd(evt) {
  const newStatus = evt.to.dataset.status; // read from data-status attribute
  fetch('/accounts/update-status/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCookie('csrftoken') },
    body: JSON.stringify({ audio_id: parseInt(card.dataset.audioId), status: newStatus }),
  });
  syncState(); // update column counters and empty-state CSS
}
```

The backend validates the incoming status string against `AudioFile.STATUS_CHOICES` before writing, ensuring no invalid states can be persisted through crafted requests.

Each Kanban card also features a custom **SVG radial volume knob** (rendered via a `stroke-dasharray` arc) and a transparent `<input type="range">` progress bar overlay — both driven entirely by Vanilla JavaScript without any audio library dependency.

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Language** | Python 3.14 |
| **Web Framework** | Django 6.0.5 |
| **Database** | SQLite 3 (via Django ORM) |
| **Markup** | HTML5 (`<template>`, `<audio>`, `<dialog>`-pattern modals) |
| **Styling** | CSS3 + Tailwind CSS 3.x (CDN, JIT) |
| **Scripting** | Vanilla JavaScript (ES2022, no build step) |
| **Audio Capture** | Web Audio API (`AudioContext`, `MediaElementSourceNode`, `GainNode`, `MediaStreamDestination`) |
| **Voice Recording** | MediaRecorder API (`.webm` output) |
| **Drag & Drop** | SortableJS 1.15.3 (multi-group Kanban) |
| **Fonts** | Inter · Montserrat · JetBrains Mono (Google Fonts) |

---

## Screenshots

> Replace the placeholders below with actual screenshots once the application is running.

### Landing Page
![Landing Page](docs/screenshots/landing.png)

### Kanban Revision Board
![Kanban Board](docs/screenshots/kanban_board.png)

### Audio Player & Synchronized Comment Modal
![Comment Modal](docs/screenshots/comment_modal.png)

### Voice Note Recording in Progress
![Voice Recording](docs/screenshots/voice_recording.png)

### Admin Panel — User Management & Audit Log
![Admin Panel](docs/screenshots/admin_panel.png)

---

## Project Structure

```
SFXFlow/
└── sfxflow_project/
    ├── sfxflow_core/          # Django project configuration
    │   ├── settings.py        # Database, media, static, timezone (Europe/Istanbul)
    │   └── urls.py            # Root URL dispatcher + media serving
    │
    ├── accounts/              # Primary application (auth + core views)
    │   ├── models.py          # ActionLog — admin audit trail
    │   ├── views.py           # dashboard, kanban, comments, auth, admin panel
    │   └── urls.py            # /accounts/* routes
    │
    ├── library/               # Audio asset models
    │   └── models.py          # Folder (self-ref FK tree) · AudioFile (status, duration)
    │
    ├── feedback/              # Feedback & messaging models
    │   └── models.py          # Comment (text + voice, soft-delete) · ContactMessage
    │
    ├── templates/             # All HTML templates (no app-level subdirectory split)
    │   ├── index.html         # Public landing page
    │   ├── dashboard.html     # Kanban board + audio engine (≈1 500 lines)
    │   ├── admin_dashboard.html
    │   ├── login.html
    │   ├── register.html
    │   └── contact.html
    │
    └── media/                 # User-uploaded files (gitignored in production)
        ├── sfx_library/       # Audio files (.mp3, .wav)
        └── voice_notes/       # Recorded voice comments (.webm)
```

---

## Installation & Setup

### Prerequisites

- Python **3.10+** (project was developed on 3.14)
- `pip` package manager
- A terminal with `git` available

---

### Step 1 — Clone the Repository

```bash
# Download the project source code to your local machine
git clone https://github.com/your-username/SFXFlow.git

# Navigate into the project root directory
cd SFXFlow
```

### Step 2 — Create and Activate a Virtual Environment

```bash
# Create an isolated Python environment so dependencies don't conflict
# with other projects on your machine
python -m venv venv

# Activate the environment — use the correct command for your OS:

# macOS / Linux:
source venv/bin/activate

# Windows (Command Prompt):
venv\Scripts\activate.bat

# Windows (PowerShell):
venv\Scripts\Activate.ps1
```

### Step 3 — Install Dependencies

```bash
# Install Django and all required packages into the virtual environment
pip install django

# Optional: freeze exact versions for reproducibility
# pip freeze > requirements.txt
```

> **Note:** The project currently has no `requirements.txt`. If one has been added to the repository since this writing, prefer `pip install -r requirements.txt` instead.

### Step 4 — Navigate to the Django Project Directory

```bash
# All manage.py commands must be run from the directory that contains manage.py
cd sfxflow_project
```

### Step 5 — Apply Database Migrations

```bash
# Create the SQLite database file and apply all schema migrations
# This generates db.sqlite3 with all required tables
python manage.py migrate
```

### Step 6 — Create a Superuser Account

```bash
# Create an admin account that has full access to the management panel,
# can activate new users, delete comments, and view the audit log.
# You will be prompted to enter a username, email, and password.
python manage.py createsuperuser
```

### Step 7 — Create the Required Media Directories

```bash
# Django serves user-uploaded files from these directories.
# They must exist before any file upload is attempted.

# macOS / Linux:
mkdir -p media/sfx_library media/voice_notes

# Windows (PowerShell):
New-Item -ItemType Directory -Force -Path media\sfx_library, media\voice_notes
```

### Step 8 — Start the Development Server

```bash
# Launch the built-in Django development server on port 8000
python manage.py runserver

# To bind to a different port (e.g., 8080):
# python manage.py runserver 8080
```

The application will be available at **http://127.0.0.1:8000/**.

---

## Usage

### Authentication Flow

New user registrations are **inactive by default** (`is_active=False`). A superuser must activate each account via the Admin Panel before the user can log in. This prevents unauthorized access in team environments.

```
Register → [Pending Activation] → Superuser approves → Login → Dashboard
```

Login is **email-based**: Django's internal `username` field is auto-generated as `{email_prefix}_{uuid8}` and is never exposed to users.

### Uploading Audio

1. Select a folder from the sidebar (a folder **must** be selected before uploading).
2. Click **Ses Yükle** (Upload Audio) in the board header.
3. Enter a title and select a `.mp3` or `.wav` file.
4. The file lands in the **İncelenecek** (To Review) column automatically.

### Leaving Feedback

1. Click the **Yorum** or **Sesli Not** button on any card, or click the comment count badge.
2. In the modal, type a text note, record a voice note, or both.
3. For voice recording: click **SESLİ YORUM YAP**, speak your feedback, then click again to stop. The voice note is mixed with the background track and captured as a single `.webm` file.
4. Click **Gönder** to submit. The comment appears instantly without a page reload.

### Moving Cards Between Stages

1. Enable **Sürükleme Modu** (Drag Mode) via the toggle in the board header.
2. Drag any card from one column to another.
3. The new stage is persisted to the database immediately via a background AJAX call.

---

## API Endpoints

All endpoints require a valid Django session cookie. Endpoints marked `[POST-JSON]` expect `Content-Type: application/json`; others use `multipart/form-data` or `application/x-www-form-urlencoded`.

| Method | URL | Description | Auth |
|---|---|---|---|
| `GET` | `/` | Landing page | Public |
| `GET` | `/dashboard/` | Kanban board (accepts `?folder=<id>`) | Public |
| `POST` | `/accounts/update-status/` | Update audio file stage `[POST-JSON]` | Login required |
| `POST` | `/accounts/create-folder/` | Create a new folder | Login required |
| `POST` | `/accounts/upload-audio/` | Upload an audio file | Login required |
| `POST` | `/accounts/post-comment/` | Submit text or voice comment | Login required |
| `POST` | `/accounts/delete-comment/` | Soft-delete a comment | Login required |
| `GET` | `/admin-panel/` | User management & audit log | Superuser only |
| `POST` | `/api/toggle-role/<id>/` | Grant / revoke superuser status | Superuser only |
| `POST` | `/api/empty-trash/` | Permanently purge soft-deleted comments | Superuser only |
| `POST` | `/accounts/register/` | Register a new (inactive) user | Public |
| `POST` | `/accounts/login/` | Authenticate via email + password | Public |
| `GET` | `/accounts/logout/` | Terminate the current session | Login required |

---

<div align="center">

**SFXFlow** — *Designed for Professionals*

© 2026 Furkan Batuhan Koçak · [furkanbatuhankocak@gmail.com](mailto:furkanbatuhankocak@gmail.com)

</div>
