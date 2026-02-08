#!/bin/bash

# CallPilot API Test Commands
# Base URL - change if your server runs on a different port/host
BASE_URL="http://localhost:8000/api/v1"

echo "=== CallPilot API Test Commands ==="
echo ""

# ============================================
# Health Check
# ============================================
echo "1. Health Check"
echo "curl http://localhost:8000/health"
echo ""

# ============================================
# Agent Management
# ============================================
echo "2. Get or Create Default Agent"
echo "curl -X POST $BASE_URL/agents/default"
echo ""

echo "3. List All Agents"
echo "curl $BASE_URL/agents"
echo ""

echo "4. Get Agent by ID"
echo "curl $BASE_URL/agents/{agent_id}"
echo ""

echo "5. Create Custom Agent"
cat << 'EOF'
curl -X POST $BASE_URL/agents \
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
  }'
EOF
echo ""

echo "6. Update Agent"
cat << 'EOF'
curl -X PATCH $BASE_URL/agents/{agent_id} \
  -H "Content-Type: application/json" \
  -d '{
    "config": {
      "name": "Updated Agent",
      "instructions": "Updated instructions...",
      "voice": {
        "voice_id": "21m00Tcm4TlvDq8ikWAM",
        "stability": 0.6,
        "similarity_boost": 0.8
      },
      "language": {
        "code": "en"
      },
      "behavior": {
        "conversation_style": "professional",
        "response_length": "balanced",
        "allow_interruptions": true,
        "silence_timeout_seconds": 3
      }
    }
  }'
EOF
echo ""

echo "7. Delete Agent"
echo "curl -X DELETE $BASE_URL/agents/{agent_id}"
echo ""

# ============================================
# Orchestration (Main Feature)
# ============================================
echo "8. Orchestrate Mission (Make Calls)"
cat << 'EOF'
curl -X POST $BASE_URL/orchestrate \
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
      "preferred_time": "2024-02-10T14:00:00Z",
      "max_providers": 5,
      "special_requirements": ["licensed", "insured"]
    }
  }'
EOF
echo ""

echo "9. Get Mission Calls"
echo "curl $BASE_URL/mission/{mission_id}/calls"
echo ""

echo "10. Update Call Result"
cat << 'EOF'
curl -X PUT "$BASE_URL/call/{call_sid}/result?call_result=completed&availability_status=available&call_duration=120" \
  -H "Content-Type: application/json"
EOF
echo ""

# ============================================
# Tools (Agent Function Calling)
# ============================================
echo "11. Check Availability (Tool Endpoint)"
cat << 'EOF'
curl -X POST $BASE_URL/tools/check-availability \
  -H "Content-Type: application/json" \
  -d '{
    "provider_id": "provider-123",
    "datetime": "2024-02-10T14:00:00Z",
    "service_type": "plumber"
  }'
EOF
echo ""

echo "12. Schedule Appointment (Tool Endpoint)"
cat << 'EOF'
curl -X POST $BASE_URL/tools/schedule-appointment \
  -H "Content-Type: application/json" \
  -d '{
    "provider_id": "provider-123",
    "client_name": "John Doe",
    "client_phone": "+1234567890",
    "datetime": "2024-02-10T14:00:00Z",
    "service_type": "plumber",
    "notes": "Fix leaking pipe"
  }'
EOF
echo ""

# ============================================
# Webhooks
# ============================================
echo "13. ElevenLabs Call Complete Webhook"
cat << 'EOF'
curl -X POST $BASE_URL/webhooks/elevenlabs/call-complete \
  -H "Content-Type: application/json" \
  -H "X-ElevenLabs-Signature: your-signature" \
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
  }'
EOF
echo ""

echo "14. ElevenLabs Call Update Webhook"
cat << 'EOF'
curl -X POST $BASE_URL/webhooks/elevenlabs/call-update \
  -H "Content-Type: application/json" \
  -d '{
    "call_id": "call-123",
    "status": "in_progress"
  }'
EOF
echo ""

# ============================================
# Appointments
# ============================================
echo "15. Create Appointment"
cat << 'EOF'
curl -X POST $BASE_URL/appointments \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user-123",
    "provider_name": "ABC Plumbing",
    "status": "pending",
    "scheduled_time": "2024-02-10T14:00:00Z"
  }'
EOF
echo ""

echo "16. List All Appointments"
echo "curl $BASE_URL/appointments"
echo ""

echo "17. Get Appointment by ID"
echo "curl $BASE_URL/appointments/{appointment_id}"
echo ""

echo "18. Get Appointments by User"
echo "curl $BASE_URL/appointments/user/{user_id}"
echo ""

# ============================================
# Providers
# ============================================
echo "19. Create Provider"
cat << 'EOF'
curl -X POST $BASE_URL/providers \
  -H "Content-Type: application/json" \
  -d '{
    "name": "ABC Plumbing",
    "phone": "+1234567890",
    "email": "contact@abcplumbing.com",
    "rating": 4.5,
    "is_active": true
  }'
EOF
echo ""

echo "20. List All Providers"
echo "curl $BASE_URL/providers"
echo ""

echo "21. Get Ranked Providers"
echo "curl $BASE_URL/providers/ranked/list?min_rating=4.0"
echo ""

echo ""
echo "=== Test Complete ==="
echo "Replace {agent_id}, {mission_id}, {call_sid}, etc. with actual IDs from responses"
