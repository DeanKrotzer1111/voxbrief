# VoxBrief

**AI Meeting Intelligence Platform** -- Transcription with speaker diarization, smart summaries, action item tracking, and semantic search.

[![CI](https://github.com/DeanKrotzer1111/voxbrief/actions/workflows/ci.yml/badge.svg)](https://github.com/DeanKrotzer1111/voxbrief/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## Architecture

```
                                     +-------------------+
                                     |   React Frontend  |
                                     | (Vite + Tailwind) |
                                     +--------+----------+
                                              |
                                     REST API / WebSocket
                                              |
                              +---------------+----------------+
                              |        FastAPI Backend         |
                              |  +----------+ +-------------+  |
                              |  | Auth/JWT | | REST Routes |  |
                              |  +----------+ +------+------+  |
                              |                      |         |
                    +---------+----------+-----------+------+  |
                    |         |          |          |       |   |
              +-----+---+ +--+----+ +---+----+ +---+---+   |   |
              |Whisper   | |GPT-4o| |ChromaDB| |Calendar|   |   |
              |Transcrip.| |Summar.| |Search  | |Sync   |   |   |
              +-----+----+ +--+---+ +---+----+ +-------+   |   |
                    |          |         |                   |   |
                    +----------+---------+----->  Celery     |   |
                                                 Workers    |   |
                              +----------------------------+   |
                              |     PostgreSQL + Redis         |
                              +--------------------------------+
```

## Features

- **Audio Upload & Processing** -- Upload meeting recordings in WAV, MP3, MP4, M4A, OGG, FLAC
- **AI Transcription** -- OpenAI Whisper with automatic speaker diarization
- **Smart Summaries** -- GPT-4o generates executive summaries, key points, and sentiment analysis
- **Action Item Extraction** -- Automatic detection of commitments with priority and assignee
- **Decision Tracking** -- Identifies and logs key decisions made in meetings
- **Semantic Search** -- ChromaDB-powered vector search across all transcripts
- **Real-time Streaming** -- WebSocket-based live transcription view
- **Team Dashboard** -- Meeting frequency, action item completion rates, team analytics
- **Export** -- PDF and Markdown report generation
- **Calendar Integration** -- Google Calendar sync (stub ready for production)

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.12, FastAPI, SQLAlchemy 2.0, Alembic |
| AI/ML | OpenAI Whisper, GPT-4o, text-embedding-3-small |
| Search | ChromaDB (vector embeddings) |
| Queue | Celery + Redis |
| Database | PostgreSQL 16 |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS |
| State | Zustand, TanStack Query |
| Auth | JWT (python-jose + bcrypt) |
| Deploy | Docker, Docker Compose, GitHub Actions CI |

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- PostgreSQL 16
- Redis 7
- ffmpeg (for audio processing)

### 1. Clone and configure

```bash
git clone https://github.com/DeanKrotzer1111/voxbrief.git
cd voxbrief
cp .env.example .env
# Edit .env with your OpenAI API key and database credentials
```

### 2. Backend setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn backend.app.main:app --reload
```

### 3. Frontend setup

```bash
cd frontend
npm install
npm run dev
```

### 4. With Docker (recommended)

```bash
docker compose up --build
```

The API will be available at `http://localhost:8000` and the frontend at `http://localhost:5173`.

API documentation: `http://localhost:8000/api/docs`

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register a new user |
| POST | `/api/auth/login` | Authenticate and get JWT |
| GET | `/api/auth/me` | Get current user profile |
| GET | `/api/meetings` | List meetings (paginated, filterable) |
| POST | `/api/meetings` | Create a meeting |
| GET | `/api/meetings/:id` | Get meeting details |
| POST | `/api/meetings/:id/upload` | Upload audio file |
| POST | `/api/meetings/:id/process` | Trigger transcription + summarization |
| GET | `/api/meetings/:id/export/markdown` | Export as Markdown |
| GET | `/api/meetings/:id/export/pdf` | Export as PDF |
| GET | `/api/transcripts/:id` | Get meeting transcript |
| GET | `/api/actions` | List action items |
| POST | `/api/actions/:meeting_id` | Create action item |
| PATCH | `/api/actions/:id` | Update action item |
| POST | `/api/search` | Semantic search |
| GET | `/api/speakers/:meeting_id` | List meeting speakers |
| GET | `/api/teams` | List teams |
| POST | `/api/teams` | Create team |
| GET | `/api/teams/:id/dashboard` | Team analytics |
| WS | `/ws/transcription/:meeting_id` | Real-time transcription |

## Testing

```bash
# Run all tests
pytest -v

# Run with coverage
pytest --cov=backend/app --cov-report=html

# Run only unit tests
pytest backend/tests/unit/ -v

# Run only integration tests
pytest backend/tests/integration/ -v
```

## Project Structure

```
voxbrief/
  backend/
    app/
      api/
        endpoints/       # REST endpoint modules
        router.py        # Central API router
        websocket.py     # WebSocket handling
      core/
        config.py        # Settings from env
        database.py      # SQLAlchemy engine/session
        security.py      # JWT + password hashing
        deps.py          # FastAPI dependencies
        celery_app.py    # Celery configuration
      models/            # SQLAlchemy ORM models
      schemas/           # Pydantic validation schemas
      services/          # Business logic layer
        transcription.py # Whisper + diarization
        summarization.py # GPT-4o summaries
        search.py        # ChromaDB vector search
        export.py        # PDF/Markdown generation
        calendar.py      # Google Calendar stub
        audio.py         # Audio validation/conversion
      utils/             # Formatting helpers
      main.py            # FastAPI app entry point
    tests/
      unit/              # 10+ unit test files
      integration/       # 7+ integration test files
  frontend/
    src/
      components/        # React UI components
      hooks/             # Custom React hooks
      services/          # API client modules
      store/             # Zustand state management
      types/             # TypeScript type definitions
      utils/             # Frontend utilities
  alembic/               # Database migrations
  .github/workflows/     # CI/CD pipeline
  docker-compose.yml     # Multi-service orchestration
  pyproject.toml         # Python project config
```

## License

MIT License - see [LICENSE](LICENSE) for details.

Copyright (c) 2026 Dean Krotzer
