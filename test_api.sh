#!/bin/bash

# CallPilot API Test Script
# Usage: ./test_api.sh
# Make sure your server is running on http://localhost:8000

BASE_URL="http://localhost:8000/api/v1"
API_BASE="http://localhost:8000"

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== CallPilot API Test Script ===${NC}\n"

# ============================================
# Health Check
# ============================================
echo -e "${YELLOW}1. Health Check${NC}"
echo "curl $API_BASE/health"
curl -s $API_BASE/health | jq '.' || echo "Response: $(curl -s $API_BASE/health)"
echo -e "\n"

# ============================================
# Agent Management
# ============================================
echo -e "${YELLOW}2. Get or Create Default Agent${NC}"
echo "curl -X POST $BASE_URL/agents/default"
DEFAULT_AGENT_RESPONSE=$(curl -s -X POST $BASE_URL/agents/default)
echo "$DEFAULT_AGENT_RESPONSE" | jq '.' || echo "$DEFAULT_AGENT_RESPONSE"
AGENT_ID=$(echo "$DEFAULT_AGENT_RESPONSE" | jq -r '.agent_id // empty')
echo -e "\n"

if [ -z "$AGENT_ID" ]; then
    echo -e "${YELLOW}3. List All Agents${NC}"
    echo "curl $BASE_URL/agents"
    curl -s $BASE_URL/agents | jq '.' || curl -s $BASE_URL/agents
    echo -e "\n"
    
    # Try to get agent ID from list
    AGENT_ID=$(curl -s $BASE_URL/agents | jq -r '.[0].agent_id // empty')
fi

if [ ! -z "$AGENT_ID" ] && [ "$AGENT_ID" != "null" ]; then
    echo -e "${YELLOW}4. Get Agent by ID${NC}"
    echo "curl $BASE_URL/agents/$AGENT_ID"
    curl -s $BASE_URL/agents/$AGENT_ID | jq '.' || curl -s $BASE_URL/agents/$AGENT_ID
    echo -e "\n"
fi

echo -e "${YELLOW}5. Create Custom Agent${NC}"
echo "curl -X POST $BASE_URL/agents -H 'Content-Type: application/json' -d '{...}'"
curl -s -X POST $BASE_URL/agents \
  -H "Content-Type: application/json" \
  -d '{
    "config": {
      "name": "Test Agent",
      "instructions": "You are a helpful assistant for booking appointments.",
      "voice": {
        "voice_id": "21m00Tcm4TlvDq8ikWAM",
        "stability": 0.5,
        "similarity_boost": 0.75
      },
      "language": {
        "code": "en",
        "accent": "us"
      },
      "behavior": {
        "conversation_style": "professional",
        "response_length": "balanced",
        "allow_interruptions": true,
        "silence_timeout_seconds": 3
      }
    }
  }' | jq '.' || echo "Request sent"
echo -e "\n"

# ============================================
# Orchestration (Main Feature)
# ============================================
echo -e "${YELLOW}6. Orchestrate Mission (Make Calls)${NC}"
echo "curl -X POST $BASE_URL/orchestrate -H 'Content-Type: application/json' -d '{...}'"
ORCHESTRATE_RESPONSE=$(curl -s -X POST $BASE_URL/orchestrate \
  -H "Content-Type: application/json" \
  -d '{
    "mission_brief": {
      "service_type": "plumber",
      "location": {
        "lat": 40.7128,
        "lng": -74.0060,
        "address": "New York, NY"
      },
      "urgency": "normal",
      "max_providers": 5,
      "special_requirements": ["licensed", "insured"]
    }
  }')
echo "$ORCHESTRATE_RESPONSE" | jq '.' || echo "$ORCHESTRATE_RESPONSE"
MISSION_ID=$(echo "$ORCHESTRATE_RESPONSE" | jq -r '.mission_id // empty')
echo -e "\n"

if [ ! -z "$MISSION_ID" ] && [ "$MISSION_ID" != "null" ]; then
    echo -e "${YELLOW}7. Get Mission Calls${NC}"
    echo "curl $BASE_URL/mission/$MISSION_ID/calls"
    curl -s $BASE_URL/mission/$MISSION_ID/calls | jq '.' || curl -s $BASE_URL/mission/$MISSION_ID/calls
    echo -e "\n"
fi

# ============================================
# Tools (Agent Function Calling)
# ============================================
echo -e "${YELLOW}8. Check Availability (Tool Endpoint)${NC}"
echo "curl -X POST $BASE_URL/tools/check-availability -H 'Content-Type: application/json' -d '{...}'"
curl -s -X POST $BASE_URL/tools/check-availability \
  -H "Content-Type: application/json" \
  -d '{
    "provider_id": "provider-123",
    "datetime": "2024-02-10T14:00:00Z",
    "service_type": "plumber"
  }' | jq '.' || echo "Request sent"
echo -e "\n"

echo -e "${YELLOW}9. Schedule Appointment (Tool Endpoint)${NC}"
echo "curl -X POST $BASE_URL/tools/schedule-appointment -H 'Content-Type: application/json' -d '{...}'"
curl -s -X POST $BASE_URL/tools/schedule-appointment \
  -H "Content-Type: application/json" \
  -d '{
    "provider_id": "provider-123",
    "client_name": "John Doe",
    "client_phone": "+1234567890",
    "datetime": "2024-02-10T14:00:00Z",
    "service_type": "plumber",
    "notes": "Fix leaking pipe"
  }' | jq '.' || echo "Request sent"
echo -e "\n"

# ============================================
# Webhooks
# ============================================
echo -e "${YELLOW}10. ElevenLabs Call Complete Webhook${NC}"
echo "curl -X POST $BASE_URL/webhooks/elevenlabs/call-complete -H 'Content-Type: application/json' -d '{...}'"
curl -s -X POST $BASE_URL/webhooks/elevenlabs/call-complete \
  -H "Content-Type: application/json" \
  -H "X-ElevenLabs-Signature: test-signature" \
  -d '{
    "call_id": "call-123",
    "status": "completed",
    "duration": 120,
    "transcript": "Hello, are you available? Yes, I am available.",
    "transcript_segments": [
      {
        "speaker": "agent",
        "text": "Hello, are you available?",
        "timestamp": 0
      },
      {
        "speaker": "user",
        "text": "Yes, I am available.",
        "timestamp": 5
      }
    ],
    "metadata": {
      "agent_id": "agent-123",
      "user_phone": "+1234567890"
    }
  }' | jq '.' || echo "Request sent"
echo -e "\n"

echo -e "${YELLOW}11. ElevenLabs Call Update Webhook${NC}"
echo "curl -X POST $BASE_URL/webhooks/elevenlabs/call-update -H 'Content-Type: application/json' -d '{...}'"
curl -s -X POST $BASE_URL/webhooks/elevenlabs/call-update \
  -H "Content-Type: application/json" \
  -d '{
    "call_id": "call-123",
    "status": "in_progress"
  }' | jq '.' || echo "Request sent"
echo -e "\n"

# ============================================
# Appointments
# ============================================
echo -e "${YELLOW}12. Create Appointment${NC}"
echo "curl -X POST $BASE_URL/appointments -H 'Content-Type: application/json' -d '{...}'"
APPOINTMENT_RESPONSE=$(curl -s -X POST $BASE_URL/appointments \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user-123",
    "provider_name": "ABC Plumbing",
    "status": "pending",
    "scheduled_time": "2024-02-10T14:00:00Z"
  }')
echo "$APPOINTMENT_RESPONSE" | jq '.' || echo "$APPOINTMENT_RESPONSE"
APPOINTMENT_ID=$(echo "$APPOINTMENT_RESPONSE" | jq -r '.id // empty')
echo -e "\n"

echo -e "${YELLOW}13. List All Appointments${NC}"
echo "curl $BASE_URL/appointments"
curl -s $BASE_URL/appointments | jq '.' || curl -s $BASE_URL/appointments
echo -e "\n"

if [ ! -z "$APPOINTMENT_ID" ] && [ "$APPOINTMENT_ID" != "null" ]; then
    echo -e "${YELLOW}14. Get Appointment by ID${NC}"
    echo "curl $BASE_URL/appointments/$APPOINTMENT_ID"
    curl -s $BASE_URL/appointments/$APPOINTMENT_ID | jq '.' || curl -s $BASE_URL/appointments/$APPOINTMENT_ID
    echo -e "\n"
fi

echo -e "${YELLOW}15. Get Appointments by User${NC}"
echo "curl $BASE_URL/appointments/user/user-123"
curl -s $BASE_URL/appointments/user/user-123 | jq '.' || curl -s $BASE_URL/appointments/user/user-123
echo -e "\n"

# ============================================
# Providers
# ============================================
echo -e "${YELLOW}16. Create Provider${NC}"
echo "curl -X POST $BASE_URL/providers -H 'Content-Type: application/json' -d '{...}'"
PROVIDER_RESPONSE=$(curl -s -X POST $BASE_URL/providers \
  -H "Content-Type: application/json" \
  -d '{
    "name": "ABC Plumbing",
    "phone": "+1234567890",
    "email": "contact@abcplumbing.com",
    "rating": 4.5,
    "is_active": true
  }')
echo "$PROVIDER_RESPONSE" | jq '.' || echo "$PROVIDER_RESPONSE"
PROVIDER_ID=$(echo "$PROVIDER_RESPONSE" | jq -r '.id // empty')
echo -e "\n"

echo -e "${YELLOW}17. List All Providers${NC}"
echo "curl $BASE_URL/providers"
curl -s $BASE_URL/providers | jq '.' || curl -s $BASE_URL/providers
echo -e "\n"

echo -e "${YELLOW}18. Get Ranked Providers${NC}"
echo "curl '$BASE_URL/providers/ranked/list?min_rating=4.0'"
curl -s "$BASE_URL/providers/ranked/list?min_rating=4.0" | jq '.' || curl -s "$BASE_URL/providers/ranked/list?min_rating=4.0"
echo -e "\n"

if [ ! -z "$PROVIDER_ID" ] && [ "$PROVIDER_ID" != "null" ]; then
    echo -e "${YELLOW}19. Get Provider by ID${NC}"
    echo "curl $BASE_URL/providers/$PROVIDER_ID"
    curl -s $BASE_URL/providers/$PROVIDER_ID | jq '.' || curl -s $BASE_URL/providers/$PROVIDER_ID
    echo -e "\n"
fi

# ============================================
# Update Call Result
# ============================================
echo -e "${YELLOW}20. Update Call Result${NC}"
echo "curl -X PUT '$BASE_URL/call/call-123/result?call_result=completed&availability_status=available&call_duration=120'"
curl -s -X PUT "$BASE_URL/call/call-123/result?call_result=completed&availability_status=available&call_duration=120" \
  -H "Content-Type: application/json" | jq '.' || echo "Request sent"
echo -e "\n"

echo -e "${GREEN}=== Test Complete ===${NC}"
echo ""
echo "Note: Replace placeholder IDs (call-123, user-123, etc.) with actual IDs from previous responses"
echo "Install jq for better JSON formatting: sudo apt install jq (or brew install jq on macOS)"
