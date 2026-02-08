# ElevenLabs Agents Implementation Guide

## Overview

This document describes the implemented ElevenLabs Agents integration for CallPilot. The implementation includes agent management, configuration, and enhanced call orchestration.

## Architecture

### Components

1. **ElevenLabsClient** (`core/elevenlabs_client.py`)
   - Enhanced HTTP client with retry logic
   - Agent management (create, read, update, delete)
   - Knowledge base management
   - Call initiation and monitoring

2. **AgentService** (`services/agent_service.py`)
   - High-level agent management
   - Default agent creation
   - Custom agent creation

3. **Agent Schemas** (`schemas/agent.py`)
   - Type-safe agent configuration models
   - Request/response models

4. **Agent Routes** (`api/v1/routes/agents.py`)
   - REST API for agent management

5. **Tools Routes** (`api/v1/routes/tools.py`)
   - Webhook endpoints for agent function calling
   - Availability checking
   - Appointment scheduling

## Usage

### 1. Get or Create Default Agent

The system automatically creates a default agent on first use:

```python
from services.agent_service import AgentService

agent_service = AgentService()
agent = await agent_service.get_or_create_default_agent()
print(f"Agent ID: {agent.agent_id}")
```

### 2. Create Custom Agent

```python
from services.agent_service import AgentService
from schemas.agent import AgentConfig, VoiceConfig, LanguageConfig, AgentBehavior, LLMConfig

agent_service = AgentService()

config = AgentConfig(
    name="Custom Service Agent",
    instructions="Your custom instructions...",
    voice=VoiceConfig(
        voice_id="21m00Tcm4TlvDq8ikWAM",
        stability=0.5,
        similarity_boost=0.75
    ),
    language=LanguageConfig(code="en", accent="us"),
    behavior=AgentBehavior(
        conversation_style="professional",
        response_length="balanced",
        allow_interruptions=True,
        silence_timeout_seconds=3
    ),
    llm=LLMConfig(
        model="gpt-4",
        temperature=0.7,
        max_tokens=1000
    )
)

agent = await agent_service.client.create_agent(config)
```

### 3. Initiate Calls with Agent ID

The orchestrator now uses agent IDs instead of inline configuration:

```python
from core.elevenlabs_client import ElevenLabsClient

client = ElevenLabsClient()

# Using agent ID (preferred)
call = await client.initiate_call(
    phone_number="+1234567890",
    agent_id="your-agent-id",
    context="Additional context for the call",
    metadata={"mission_id": "mission-123"}
)
```

### 4. API Endpoints

#### Agent Management

- `POST /api/v1/agents/` - Create agent
- `GET /api/v1/agents/` - List all agents
- `GET /api/v1/agents/{agent_id}` - Get agent details
- `PATCH /api/v1/agents/{agent_id}` - Update agent
- `DELETE /api/v1/agents/{agent_id}` - Delete agent
- `POST /api/v1/agents/default` - Get or create default agent

#### Tools (for agent function calling)

- `POST /api/v1/tools/check-availability` - Check provider availability
- `POST /api/v1/tools/schedule-appointment` - Schedule appointment

## Configuration

### Environment Variables

Add to your `.env` file:

```bash
# Required
ELEVENLABS_API_KEY=your-api-key

# Optional
ELEVENLABS_DEFAULT_AGENT_ID=your-agent-id  # Use existing agent
ELEVENLABS_DEFAULT_VOICE_ID=21m00Tcm4TlvDq8ikWAM
ELEVENLABS_WEBHOOK_URL=https://your-api.com/api/v1/webhooks/elevenlabs
```

### Default Agent Configuration

The default agent is configured with:
- Professional conversation style
- Balanced response length
- Interruptions allowed
- 3-second silence timeout
- 10-minute max conversation duration
- GPT-4 model with 0.7 temperature

## Migration from Inline Config

### Before (Old Way)

```python
agent_config = {
    "voice_id": "default",
    "first_message": "Hello...",
    "language": "en"
}

call = await client.initiate_call(
    phone_number="+1234567890",
    agent_config=agent_config,
    mission_context="Context..."
)
```

### After (New Way)

```python
# Create agent once
agent = await agent_service.get_or_create_default_agent()

# Use agent ID for all calls
call = await client.initiate_call(
    phone_number="+1234567890",
    agent_id=agent.agent_id,
    context="Context...",
    metadata={"mission_id": "mission-123"}
)
```

## Knowledge Base

### Upload Document

```python
from core.elevenlabs_client import ElevenLabsClient

client = ElevenLabsClient()

document = await client.upload_knowledge_base_document(
    agent_id="your-agent-id",
    file_path="provider_info.pdf",
    name="Provider Information"
)
```

### List Documents

```python
documents = await client.list_knowledge_base_documents("your-agent-id")
```

## Error Handling

The client includes automatic retry logic:
- Retries on 5xx server errors
- Retries on 429 rate limit errors
- Exponential backoff (1s, 2s, 4s)
- Maximum 3 retries

## Best Practices

1. **Use Agent IDs**: Always use pre-configured agent IDs instead of inline config
2. **Cache Agent IDs**: Store agent IDs in settings or database to avoid repeated lookups
3. **Monitor Calls**: Use `get_call_status()` to monitor active calls
4. **Handle Errors**: Implement proper error handling for call failures
5. **Use Context**: Pass relevant context in the `context` parameter for better agent performance

## Next Steps

1. Configure webhook URL in ElevenLabs dashboard
2. Implement actual availability checking in tools endpoints
3. Add knowledge base documents for provider information
4. Set up monitoring and analytics
5. Optimize agent instructions based on call transcripts
