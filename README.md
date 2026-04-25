# AI Music Generator

**Student:** Kawin Kaewparadai | **ID:** 6710545431
**Course:** 0129243-65 Principle of Software Design

AI Music Generator is a Django web application that generates music using the Suno AI API,
with a Strategy Pattern supporting both Mock mode (offline) and Suno mode (real AI generation).

---

## Setup Instructions

### 1. Clone & Virtual Environment

```bash
git clone https://github.com/kawin5431/ai-music-generator.git
cd ai-music-generator
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and fill in:

- `SECRET_KEY` — any random string, e.g.
  `python -c "import secrets; print(secrets.token_hex(32))"`
- `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` — from Google Cloud Console.
  Create OAuth 2.0 credentials and add the authorized redirect URI:
  `http://127.0.0.1:8000/accounts/google/callback/`

### 4. Apply Migrations

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5. Configure Google OAuth in Admin

1. Go to [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)
2. **Sites → Site** → change `example.com` to `127.0.0.1:8000`.
3. **Social Applications → Add**:
   - Provider: `Google`
   - Name: `Google`
   - Client ID & Secret: from your `.env`
   - Sites: add `127.0.0.1:8000`

---

## How to Run

### Mock Mode (No API key needed — for offline testing)

```env
GENERATOR_STRATEGY=mock
```

```bash
python manage.py runserver
```

Songs are generated instantly with a placeholder audio file. No Suno API key required.

### Suno Mode (Real AI music generation)

In `.env`:

```env
GENERATOR_STRATEGY=suno
SUNO_API_KEY=your_actual_suno_api_key
SUNO_CALLBACK_URL=https://your-ngrok-domain/generation/suno/callback/
```

Start an ngrok tunnel (required so Suno can POST back to your local server):

```bash
ngrok http 8000
```

Copy the HTTPS URL into `SUNO_CALLBACK_URL`, then run:

```bash
python manage.py runserver
```

---

## Key Features

- Google OAuth login (via `django-allauth`)
- Role-based accounts: **Creator** (can generate) and **Listener** (browse-only)
- Onboarding screen to pick a role on first login
- **Strategy Pattern** for song generation:
  - `MockSongGeneratorStrategy` — instant placeholder for offline / demo
  - `SunoSongGeneratorStrategy` — real AI generation via Suno API with background polling
- Song generation form with async polling and graceful fallback to Mock mode
  when Suno is offline or out of credits
- Community **Browse** page with search by title
- Personal **Library / Manager** page with custom named libraries (M2M with songs)
- Global floating audio player with prev / skip / pause / next controls

---

## Project Structure

```
ai-music-generator/
├── manage.py
├── requirements.txt
├── .env.example
├── README.md
├── ai_music_generator/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── music/
    ├── admin.py
    ├── middleware.py            # OnboardingMiddleware
    ├── context_processors.py    # user_role
    ├── urls.py
    ├── models/                  # Domain models (split by entity)
    ├── strategies/              # Strategy Pattern — mock + suno
    ├── services/                # Thin service layer
    ├── views/                   # home, generation, browse, manager
    ├── templatetags/
    │   └── music_extras.py      # duration_fmt filter
    └── templates/
        ├── base.html
        ├── home.html
        ├── account/             # allauth overrides
        ├── socialaccount/
        ├── user/onboarding.html
        ├── generation/index.html
        ├── browse/index.html
        ├── manager/index.html
        └── errors/not_creator.html
```

---

## Implementation Notes

1. **`music.models.User` vs `django.contrib.auth.models.User`** — these are two
   different tables. When a Django auth user logs in via Google OAuth, we
   `get_or_create` a `music.models.User` mirror (see
   `music/views/_helpers.py::get_music_user`) and auto-create a default
   `Library` named `My Library` for them during onboarding.

2. **Strategy inputs.** Both strategies receive the same dict:
   `{'user': music_user, 'title': str, 'occasion': str, 'mood': str,
     'voice_style': str, 'description': str, 'is_public': bool}` and return a
   persisted `Song` instance (plus a linked `GenerationRequest`).

3. **Suno response parsing.** The Suno polling code and webhook callback
   handle both response formats:
   - Modern: `response.data.response.sunoData[0].audioUrl`
   - Legacy: `response.data.data[0].audio_url`

4. **Graceful fallback.** If the Suno API is offline, out of credits, or returns
   an error, `create_song` returns a JSON body with `status: "suno_offline"`,
   `"suno_no_credits"`, or `"suno_error"`. The UI then offers to re-run the
   same request with `MockSongGeneratorStrategy` (free, offline).

5. **Libraries vs song ownership.** A `Song` is owned by one `User` via a
   foreign key. A `Library` belongs to one `User` and collects songs via an
   M2M relationship, so a single song can live in multiple libraries and users
   can maintain several themed libraries.

---

## Class Diagram (MVT Architecture)

```mermaid
classDiagram
    %% ── Models (M) ──────────────────────────────────────────
    class User {
        +int id
        +str email
        +str display_name
        +str role
        +datetime created_at
    }

    class UserProfile {
        +User user
        +str bio
        +str avatar_url
    }

    class Library {
        +int id
        +str name
        +User owner
        +ManyToMany~Song~ songs
        +datetime created_at
        +add_song(song)
        +remove_song(song)
    }

    class Song {
        +int id
        +str title
        +str audio_url
        +str cover_url
        +int duration_seconds
        +str occasion
        +str mood
        +str voice_style
        +bool is_public
        +User creator
        +datetime created_at
    }

    class GenerationRequest {
        +int id
        +User user
        +Song song
        +str status
        +str strategy_used
        +str error_message
        +datetime requested_at
        +datetime completed_at
    }

    class ContentFilterResult {
        +int id
        +GenerationRequest request
        +bool passed
        +str reason
    }

    class ShareLink {
        +int id
        +Song song
        +User created_by
        +str token
        +datetime expires_at
        +is_valid()
    }

    class Favorite {
        +int id
        +User user
        +Song song
        +datetime created_at
    }

    class DownloadRecord {
        +int id
        +User user
        +Song song
        +datetime downloaded_at
    }

    %% ── Strategy Pattern ─────────────────────────────────────
    class SongGeneratorStrategy {
        <<abstract>>
        +generate(params) Song
    }

    class MockSongGeneratorStrategy {
        +generate(params) Song
    }

    class SunoSongGeneratorStrategy {
        +generate(params) Song
        -_poll_status(job_id)
        -_parse_response(response) str
    }

    class StrategyFactory {
        +get_strategy(name) SongGeneratorStrategy
    }

    %% ── Services (between V and M) ───────────────────────────
    class GenerationService {
        +create_song(user, form_data) Song
    }

    class BrowseService {
        +get_public_songs(query) QuerySet
    }

    class LibraryService {
        +get_user_libraries(user) QuerySet
        +add_song_to_library(library, song)
    }

    %% ── Views (V) ────────────────────────────────────────────
    class GenerationView {
        +get(request) HttpResponse
        +post(request) JsonResponse
        +status(request, song_id) JsonResponse
    }

    class BrowseView {
        +index(request) HttpResponse
    }

    class ManagerView {
        +index(request) HttpResponse
        +create_library(request) JsonResponse
        +add_to_library(request) JsonResponse
    }

    class UserView {
        +onboarding(request) HttpResponse
        +set_role(request) JsonResponse
    }

    %% ── Relationships ────────────────────────────────────────
    User "1" --> "0..1" UserProfile : has
    User "1" --> "*" Library : owns
    User "1" --> "*" Song : creates
    Library "*" --> "*" Song : contains
    Song "1" --> "*" GenerationRequest : generated by
    GenerationRequest "1" --> "0..1" ContentFilterResult : filtered by
    Song "1" --> "*" ShareLink : shared via
    User "1" --> "*" Favorite : favorites
    Song "1" --> "*" Favorite : favorited in
    User "1" --> "*" DownloadRecord : downloads
    Song "1" --> "*" DownloadRecord : downloaded in

    SongGeneratorStrategy <|-- MockSongGeneratorStrategy : implements
    SongGeneratorStrategy <|-- SunoSongGeneratorStrategy : implements
    StrategyFactory --> SongGeneratorStrategy : creates

    GenerationService --> StrategyFactory : uses
    GenerationService --> Song : creates
    GenerationService --> GenerationRequest : creates

    GenerationView --> GenerationService : calls
    BrowseView --> BrowseService : calls
    ManagerView --> LibraryService : calls
```

---

## Sequence Diagram — Song Generation Use Case

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant GenerationView
    participant GenerationService
    participant StrategyFactory
    participant Strategy as MockSongGeneratorStrategy<br/>(or SunoSongGeneratorStrategy)
    participant DB as Database

    User->>Browser: Fill generation form and submit
    Browser->>GenerationView: POST /generation/create/
    GenerationView->>GenerationView: Validate form & get music_user

    GenerationView->>GenerationService: create_song(user, params)
    GenerationService->>StrategyFactory: get_strategy(GENERATOR_STRATEGY)
    StrategyFactory-->>GenerationService: strategy instance

    GenerationService->>Strategy: generate(params)

    alt Mock Mode
        Strategy->>DB: Song.objects.create(audio_url=placeholder)
        DB-->>Strategy: song instance
    else Suno Mode
        Strategy->>Strategy: POST to Suno API
        Strategy->>Strategy: Poll job status (background thread)
        Strategy->>DB: Song.objects.create(audio_url=real_url)
        DB-->>Strategy: song instance
    end

    Strategy->>DB: GenerationRequest.objects.create(song, status="completed")
    Strategy-->>GenerationService: song
    GenerationService-->>GenerationView: song

    GenerationView-->>Browser: JSON { status: "completed", song_id: X }

    loop Poll until done (Suno only)
        Browser->>GenerationView: GET /generation/status/<song_id>/
        GenerationView->>DB: Song.objects.get(id=song_id)
        DB-->>GenerationView: song
        GenerationView-->>Browser: JSON { status: "pending" | "completed" }
    end

    Browser->>Browser: Render song card + audio player
    User->>Browser: Play song 🎵
```
