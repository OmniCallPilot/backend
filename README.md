# CallPilot Backend

Professional FastAPI backend following SOLID principles with Service-Repository Pattern and ElevenLabs Agents integration.

## Architecture

```
├── api/              # API routes (versioned)
│   └── v1/          # API version 1
│       └── routes/   # Route handlers
├── core/             # Core functionality
│   ├── config.py    # Application configuration
│   ├── database.py  # Supabase client
│   ├── elevenlabs_client.py  # ElevenLabs Agents client
│   └── security.py  # Security utilities (JWT, password hashing)
├── models/           # Database models (SQLModel)
├── repositories/     # Data access layer (Supabase/DB)
├── services/         # Business logic layer
├── schemas/          # Pydantic schemas (API validation)
└── migrations/       # Database migration SQL files
```

## Setup

### 1. Install Dependencies

```bash
# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy `env.example` to `.env` and fill in your credentials:

```bash
cp env.example .env
```

Required environment variables:
```bash
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-supabase-service-role-key

# External APIs
GOOGLE_PLACES_API_KEY=your-google-places-api-key
ELEVENLABS_API_KEY=your-elevenlabs-api-key  # Must have convai_write permission

# Optional
ELEVENLABS_DEFAULT_AGENT_ID=your-agent-id
ELEVENLABS_DEFAULT_VOICE_ID=21m00Tcm4TlvDq8ikWAM
ELEVENLABS_WEBHOOK_URL=https://your-api.com/api/v1/webhooks/elevenlabs
```

### 3. Database Setup

Run the migration SQL in Supabase:

1. Go to your Supabase project dashboard
2. Navigate to **SQL Editor**
3. Open `migrations/001_initial_schema.sql`
4. Copy and paste the contents
5. Click **Run**

This creates:
- `missions` table
- `call_instances` table
- `providers` table
- `appointments` table

### 4. Run the Server

```bash
# Development mode (with auto-reload)
uvicorn main:app --reload

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

The server will start on `http://localhost:8000`

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **API Base**: http://localhost:8000/api/v1

## API Endpoints

### Health Check
- `GET /health` - Health check endpoint

### Agents Management
- `POST /api/v1/agents/` - Create agent
- `GET /api/v1/agents/` - List all agents
- `GET /api/v1/agents/{agent_id}` - Get agent details
- `PATCH /api/v1/agents/{agent_id}` - Update agent
- `DELETE /api/v1/agents/{agent_id}` - Delete agent
- `POST /api/v1/agents/default` - Get or create default agent

### Orchestration
- `POST /api/v1/orchestrate` - Orchestrate mission (make parallel calls)
- `GET /api/v1/mission/{mission_id}/calls` - Get mission calls
- `PUT /api/v1/call/{call_sid}/result` - Update call result

### Tools (Agent Function Calling)
- `POST /api/v1/tools/check-availability` - Check provider availability
- `POST /api/v1/tools/schedule-appointment` - Schedule appointment

### Webhooks
- `POST /api/v1/webhooks/elevenlabs/call-complete` - Handle call completion
- `POST /api/v1/webhooks/elevenlabs/call-update` - Handle call updates

### Appointments
- `POST /api/v1/appointments/` - Create appointment
- `GET /api/v1/appointments/` - List appointments
- `GET /api/v1/appointments/{appointment_id}` - Get appointment
- `GET /api/v1/appointments/user/{user_id}` - Get user appointments
- `POST /api/v1/appointments/booking-swarm` - Trigger booking swarm

### Providers
- `POST /api/v1/providers/` - Create provider
- `GET /api/v1/providers/` - List providers
- `GET /api/v1/providers/{provider_id}` - Get provider
- `GET /api/v1/providers/ranked/list` - Get ranked providers

## Testing

Use the provided test script:

```bash
chmod +x test_api.sh
./test_api.sh
```

Or use individual curl commands from `test_api.sh`

## Architecture Principles

- **Routes** (`api/v1/routes/`): Only handle HTTP logic (requests/responses)
- **Services** (`services/`): Contain business logic (e.g., ranking providers, orchestration)
- **Repositories** (`repositories/`): Handle data persistence (Supabase/DB)
- **Models** (`models/`): SQLModel for database models
- **Schemas** (`schemas/`): Pydantic for API validation

## ElevenLabs Agents Integration

This backend integrates with ElevenLabs Conversational AI Agents for voice-based appointment booking:

- **Agent Management**: Create, configure, and manage AI agents
- **Call Orchestration**: Launch parallel calls to multiple providers
- **Knowledge Base**: Upload provider information documents
- **Tools Integration**: Webhook endpoints for agent function calling
- **Real-time Monitoring**: Track call status and results

### Getting Started with Agents

1. **Create Default Agent**:
   ```bash
   curl -X POST http://localhost:8000/api/v1/agents/default
   ```

2. **Orchestrate Mission**:
   ```bash
   curl -X POST http://localhost:8000/api/v1/orchestrate \
     -H "Content-Type: application/json" \
     -d '{
       "mission_brief": {
         "service_type": "plumber",
         "location": {"lat": 40.7128, "lng": -74.0060},
         "max_providers": 5
       }
     }'
   ```

## Requirements

- Python 3.10+
- Supabase account
- ElevenLabs account with Agents API access
- Google Places API key

## Troubleshooting

1. **Import errors**: Make sure virtual environment is activated
2. **Missing API keys**: Check your `.env` file
3. **Port already in use**: Change port with `--port 8001`
4. **Invalid API key**: Ensure ElevenLabs API key has `convai_write` permission
5. **Database errors**: Run migrations in Supabase SQL Editor
