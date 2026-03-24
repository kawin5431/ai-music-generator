# AI Music Generator — Domain Layer (Exercise 3)

**Student:** Kawin Kaewparadai  
**Student ID:** 6710545431  
**Course:** 0129243-65 Principle of Software Design  
**Exercise:** Exercise 3 — Domain Layer Implementation (Django)

---

## Project Overview

This project implements the **Domain Layer** of the AI Music Generator system using Django ORM.  
It is based on the domain model designed in Exercise 2.

### Domain Entities Implemented

| Model | Type | Description |
|---|---|---|
| `User` | Entity | Authenticated user via Google OAuth |
| `Library` | Entity | Personal song collection (1-to-1 with User) |
| `Song` | Entity | Generated music asset with metadata |
| `GenerationRequest` | Entity | AI music generation job with embedded Prompt |
| `ContentFilterResult` | Entity | Result of prompt validation (mapped from Value Object) |
| `ShareLink` | Entity | Public URL for sharing a song |
| `Favorite` | Entity | Song bookmarked by a user |
| `DownloadRecord` | Entity | Audit record of download attempts |

### Enumerations

| Enum | Values |
|---|---|
| `GenStatus` | `QUEUED`, `GENERATING`, `SUCCESS`, `FAILED` |
| `AudioFormat` | `MP3`, `WAV` |

---

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd ai-music-generator
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply Migrations

```bash
python manage.py migrate
```

### 5. Create a Superuser (for Django Admin)

```bash
python manage.py createsuperuser
```

### 6. Run the Development Server

```bash
python manage.py runserver
```

### 7. Access Django Admin

Open your browser at: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)  
Log in with the superuser credentials you created.

---

## CRUD API Endpoints

Base URL: `http://127.0.0.1:8000/api/`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/users/` | List all users |
| POST | `/api/users/` | Create a user |
| GET | `/api/users/<id>/` | Get user detail |
| PUT | `/api/users/<id>/` | Update a user |
| DELETE | `/api/users/<id>/` | Delete a user |
| GET | `/api/songs/` | List all songs |
| POST | `/api/songs/` | Create a song |
| GET | `/api/songs/<id>/` | Get song detail |
| PUT | `/api/songs/<id>/` | Update a song |
| DELETE | `/api/songs/<id>/` | Delete a song |
| GET | `/api/generation-requests/` | List all generation requests |
| POST | `/api/generation-requests/` | Create a generation request |
| GET | `/api/favorites/` | List all favorites |
| POST | `/api/favorites/` | Add a favorite |
| DELETE | `/api/favorites/<id>/` | Remove a favorite |
| GET | `/api/downloads/` | List all download records |
| POST | `/api/downloads/` | Create a download record |

---

## CRUD Evidence

### CREATE — User + Library

```bash
curl -X POST http://127.0.0.1:8000/api/users/ \
  -H "Content-Type: application/json" \
  -d '{"user_id": "google_sub_001", "email": "kawin@example.com", "display_name": "Kawin"}'
```

**Response:**
```json
{"id": 1, "user_id": "google_sub_001", "display_name": "Kawin"}
```
> Library is automatically created for every new User (C3: A User has exactly one Library).

---

### CREATE — Song

```bash
curl -X POST http://127.0.0.1:8000/api/songs/ \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "title": "Birthday Song",
    "occasion": "Birthday",
    "mood": "Happy",
    "voice_style": "Upbeat",
    "description": "A fun birthday celebration song",
    "audio_url": "https://example.com/audio/birthday.mp3",
    "duration_sec": 180,
    "status": "SUCCESS",
    "format": "MP3"
  }'
```

**Response:**
```json
{"id": 1, "song_id": "a1b2c3d4-...", "title": "Birthday Song"}
```

---

### READ — List Songs

```bash
curl http://127.0.0.1:8000/api/songs/
```

**Response:**
```json
[
  {
    "id": 1,
    "song_id": "a1b2c3d4-...",
    "title": "Birthday Song",
    "occasion": "Birthday",
    "mood": "Happy",
    "status": "SUCCESS",
    "format": "MP3",
    "user__display_name": "Kawin"
  }
]
```

---

### UPDATE — Song

```bash
curl -X PUT http://127.0.0.1:8000/api/songs/1/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Happy Birthday Song", "status": "SUCCESS"}'
```

**Response:**
```json
{"id": 1, "title": "Happy Birthday Song", "status": "SUCCESS"}
```

---

### DELETE — Song

```bash
curl -X DELETE http://127.0.0.1:8000/api/songs/1/
```

**Response:**
```json
{"message": "Deleted"}
```

---

### CREATE — Favorite (with C7 constraint)

```bash
curl -X POST http://127.0.0.1:8000/api/favorites/ \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "song_id": 1}'
```

**Response:**
```json
{"id": 1, "is_own": true}
```

> Attempting to favorite the same song twice returns:
```json
{"error": "Already favorited (C7)"}
```

---

### CREATE — Download Record

```bash
curl -X POST http://127.0.0.1:8000/api/downloads/ \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "song_id": 1, "format": "MP3", "success": true}'
```

**Response:**
```json
{"id": 1, "success": true}
```

---

## Domain Constraints Applied

| Constraint | Implementation |
|---|---|
| C3: User has exactly one Library | `OneToOneField` on Library → User; Library auto-created on User creation |
| C2: Song belongs to exactly one User | `ForeignKey(User)` on Song with `CASCADE` |
| C7: Cannot favorite same Song twice | `unique_together = ('user', 'song')` on Favorite; API returns 400 if duplicate |
| C6: Download failure recorded | `success` + `error_message` fields on DownloadRecord |
| C5: ShareLink must not expose User data | ShareLink stores only `url` and `created_at`, no User reference |

---

## Screenshots

### CREATE — Add User
![Add User](picture/add_user.png)

### CREATE — Add Library
![Add Library](picture/add_library.png)

### CREATE — Add Song (Part 1)
![Add Song 1](picture/add_song1.png)

### CREATE — Add Song (Part 2)
![Add Song 2](picture/add_song2.png)

### READ — Song List
![Read Song](picture/read_song.png)

### READ — Song added successfully
![Song List](picture/song_list.png)

### UPDATE — Edit Song title to "Birthday Song1"
![Update Song](picture/update_song.png)

### DELETE — Confirm delete "Birthday Song1 by Kawin"
![Delete Song](picture/delete_song.png)

---

## Project Structure

```
ai_music_generator/
├── manage.py
├── requirements.txt
├── README.md
├── db.sqlite3
├── ai_music_generator/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── music/
    ├── __init__.py
    ├── admin.py
    ├── models.py
    ├── views.py
    ├── urls.py
    └── migrations/
        ├── __init__.py
        └── 0001_initial.py
```
