# CallPilot Backend - Release v1.0.0

**Release Date:** February 2025  
**Version:** 1.0.0  
**Status:** Production Ready

---

## Overview

CallPilot Backend is a FastAPI-based orchestration system that leverages ElevenLabs Conversational AI Agents to automate appointment booking through parallel voice calls to multiple service providers.

## Key Features

### 🤖 ElevenLabs Agents Integration
- **Agent Management**: Full CRUD operations for AI agents
- **Default Agent**: Automatic creation and caching of default CallPilot agent
- **Agent Configuration**: Voice, language, behavior, and LLM settings
- **Knowledge Base**: Document upload and management for agent context
- **Tools Integration**: Webhook endpoints for agent function calling

### 📞 Call Orchestration
- **Parallel Call Execution**: Launch multiple calls simultaneously using asyncio
- **Provider Discovery**: Google Places API integration for finding service providers
- **Smart Scoring**: Multi-factor ranking algorithm (rating, distance, availability)
- **Call Tracking**: Complete call lifecycle management and status tracking

### 🗄️ Database & Storage
- **Supabase Integration**: PostgreSQL database via Supabase REST API
- **Schema Management**: SQL migrations for all tables
- **Real-time Updates**: Supabase Realtime support for live UI updates

### 🔧 API Features
- **RESTful API**: Comprehensive REST endpoints for all operations
- **Webhook Support**: ElevenLabs webhook handlers for call events
- **Error Handling**: Detailed error messages and proper HTTP status codes
- **Type Safety**: Full Pydantic validation and SQLModel integration

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    FastAPI Application                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │   Routes     │  │   Services   │  │ Repositories │  │
│  │  (HTTP)      │→ │ (Business)   │→ │  (Data)      │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────┘
         │                    │                    │
         ▼                    ▼                    ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│ ElevenLabs  │    │   Google     │    │   Supabase   │
│   Agents    │    │   Places    │    │  Database    │
└──────────────┘    └──────────────┘    └──────────────┘
```

## Installation

### Prerequisites
- Python 3.10+
- Supabase account
- ElevenLabs account with Agents API access (`convai_write` permission)
- Google Places API key

### Quick Start

1. **Clone and Setup**
   ```bash
   cd backend
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configure Environment**
   ```bash
   cp env.example .env
   # Edit .env with your API keys
   ```

3. **Database Migration**
   - Go to Supabase SQL Editor
   - Run `migrations/001_initial_schema.sql`

4. **Start Server**
   ```bash
   uvicorn main:app --reload
   ```

## API Endpoints

### Agent Management
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/agents/` | Create agent |
| GET | `/api/v1/agents/` | List agents |
| GET | `/api/v1/agents/{id}` | Get agent |
| PATCH | `/api/v1/agents/{id}` | Update agent |
| DELETE | `/api/v1/agents/{id}` | Delete agent |
| POST | `/api/v1/agents/default` | Get/create default agent |

### Orchestration
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/orchestrate` | Launch parallel calls |
| GET | `/api/v1/mission/{id}/calls` | Get mission calls |
| PUT | `/api/v1/call/{call_sid}/result` | Update call result |

### Tools
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/tools/check-availability` | Check provider availability |
| POST | `/api/v1/tools/schedule-appointment` | Schedule appointment |

### Webhooks
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/webhooks/elevenlabs/call-complete` | Handle call completion |
| POST | `/api/v1/webhooks/elevenlabs/call-update` | Handle call updates |

### Appointments & Providers
- Full CRUD operations for appointments
- Provider management with ranking
- See README.md for complete list

## Configuration

### Required Environment Variables

```bash
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key

# External APIs
GOOGLE_PLACES_API_KEY=your-google-places-key
ELEVENLABS_API_KEY=your-elevenlabs-key  # Must have convai_write permission
```

### Optional Configuration

```bash
ELEVENLABS_DEFAULT_AGENT_ID=your-agent-id
ELEVENLABS_DEFAULT_VOICE_ID=21m00Tcm4TlvDq8ikWAM
ELEVENLABS_WEBHOOK_URL=https://your-api.com/api/v1/webhooks/elevenlabs
```

## Database Schema

### Tables Created
- **missions**: Mission/orchestration tracking
- **call_instances**: Individual call records with scoring
- **providers**: Provider information and ratings
- **appointments**: Appointment scheduling

### Key Features
- Auto-updating `updated_at` timestamps
- Indexes on frequently queried fields
- Foreign key relationships
- Check constraints for status fields

## Testing

### Automated Testing
```bash
./test_api.sh
```

### Manual Testing
See `test_api.sh` for all curl commands or use Swagger UI at `/docs`

## Dependencies

### Core
- `fastapi==0.109.0` - Web framework
- `uvicorn[standard]==0.27.0` - ASGI server
- `pydantic==2.5.3` - Data validation
- `sqlmodel==0.0.14` - Database models

### External Services
- `elevenlabs>=2.34.0` - ElevenLabs Agents SDK
- `supabase>=2.27.0` - Supabase client
- `httpx>=0.28.0` - HTTP client
- `websockets>=13.0` - WebSocket support

## Breaking Changes

None - This is the initial release.

## Migration Guide

### From Previous Versions
N/A - Initial release

### Database Migration
Run `migrations/001_initial_schema.sql` in Supabase SQL Editor before first use.

## Known Issues

1. **API Key Permissions**: Ensure ElevenLabs API key has `convai_write` permission
2. **Call Initiation**: Currently uses HTTP API (SDK doesn't fully support call initiation)
3. **Webhook Signatures**: Signature verification should be implemented for production

## Performance Considerations

- **Parallel Calls**: Uses `asyncio.gather()` for concurrent call execution
- **Database**: Supabase connection pooling handles concurrent requests
- **Rate Limiting**: Implement rate limiting for production use
- **Caching**: Agent IDs are cached to reduce API calls

## Security

### Current Implementation
- API key validation
- Environment variable protection
- Input validation via Pydantic

### Recommended for Production
- Webhook signature verification
- Rate limiting
- API authentication/authorization
- HTTPS enforcement
- CORS configuration
- Request logging and monitoring

## Monitoring & Observability

### Available Metrics
- Call success rates
- Average call duration
- Provider scoring distribution
- API response times

### Logging
- Application logs via uvicorn
- Error tracking in exception handlers
- Webhook event logging

## Roadmap

### Planned Features
- [ ] Webhook signature verification
- [ ] Rate limiting middleware
- [ ] Authentication/authorization
- [ ] Advanced analytics dashboard
- [ ] Cost tracking and optimization
- [ ] Agent versioning support
- [ ] Custom LLM model integration
- [ ] Multi-language support

## Support

### Documentation
- **README.md**: Setup and usage guide
- **API Docs**: Swagger UI at `/docs`
- **Test Script**: `test_api.sh` for API examples

### Common Issues
- See README.md Troubleshooting section
- Check error messages for specific guidance
- Verify API keys have correct permissions

## Changelog

### v1.0.0 (February 2025)
- Initial release
- ElevenLabs Agents integration
- Call orchestration system
- Supabase database integration
- Complete REST API
- Webhook handlers
- Agent management
- Provider discovery and scoring

## License

See LICENSE file for details.

## Contributors

CallPilot Development Team

---

**For detailed API documentation, visit:** http://localhost:8000/docs  
**For setup instructions, see:** README.md  
**For testing, run:** ./test_api.sh
