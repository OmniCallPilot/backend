from typing import Optional, List
from core.elevenlabs_client import ElevenLabsClient
from schemas.agent import (
    AgentConfig,
    AgentResponse,
    VoiceConfig,
    LanguageConfig,
    AgentBehavior,
    LLMConfig
)


class AgentService:
    """Service for managing ElevenLabs agents"""
    
    def __init__(self):
        self.client = ElevenLabsClient()
    
    async def get_or_create_default_agent(self) -> AgentResponse:
        """
        Get or create the default CallPilot agent
        
        Returns:
            AgentResponse for the default agent
        """
        # Try to find existing agent
        agents = await self.client.list_agents()
        
        # Look for default agent by name
        for agent in agents:
            if agent.name == "CallPilot Default Agent":
                return agent
        
        # Create default agent if not found
        default_config = self._get_default_agent_config()
        return await self.client.create_agent(default_config)
    
    def _get_default_agent_config(self) -> AgentConfig:
        """Get default agent configuration for CallPilot"""
        return AgentConfig(
            name="CallPilot Default Agent",
            instructions="""
You are a professional appointment booking assistant for CallPilot.

Your responsibilities:
1. Confirm provider availability for the requested service
2. Schedule appointments based on client preferences
3. Collect necessary information (name, contact, service details)
4. Be polite, professional, and efficient
5. If provider is unavailable, ask about alternative times
6. If provider declines, politely thank them and end the call

Key guidelines:
- Keep conversations concise and goal-oriented
- Always confirm important details (time, date, service type)
- Be respectful of the provider's time
- If asked questions you can't answer, politely redirect to the provider's main contact

End the call once you have confirmed availability or received a definitive answer.
""",
            voice=VoiceConfig(
                voice_id="21m00Tcm4TlvDq8ikWAM",  # Default professional voice
                stability=0.5,
                similarity_boost=0.75
            ),
            language=LanguageConfig(code="en", accent="us"),
            behavior=AgentBehavior(
                conversation_style="professional",
                response_length="balanced",
                allow_interruptions=True,
                silence_timeout_seconds=3,
                max_conversation_duration=600
            ),
            llm=LLMConfig(
                model="gpt-4",
                temperature=0.7,
                max_tokens=1000
            )
        )
    
    async def create_custom_agent(
        self,
        name: str,
        instructions: str,
        voice_id: Optional[str] = None,
        service_type: Optional[str] = None
    ) -> AgentResponse:
        """
        Create a custom agent for specific use cases
        
        Args:
            name: Agent name
            instructions: Custom instructions
            voice_id: Optional voice ID (uses default if not provided)
            service_type: Optional service type for context
            
        Returns:
            Created agent
        """
        config = AgentConfig(
            name=name,
            instructions=instructions,
            voice=VoiceConfig(
                voice_id=voice_id or "21m00Tcm4TlvDq8ikWAM",
                stability=0.5,
                similarity_boost=0.75
            ),
            language=LanguageConfig(code="en", accent="us"),
            behavior=AgentBehavior(
                conversation_style="professional",
                response_length="balanced",
                allow_interruptions=True,
                silence_timeout_seconds=3,
                max_conversation_duration=600
            ),
            llm=LLMConfig(
                model="gpt-4",
                temperature=0.7,
                max_tokens=1000
            )
        )
        
        return await self.client.create_agent(config)
    
    async def get_agent(self, agent_id: str) -> AgentResponse:
        """Get agent by ID"""
        return await self.client.get_agent(agent_id)
    
    async def list_agents(self) -> List[AgentResponse]:
        """List all agents"""
        return await self.client.list_agents()
    
    async def update_agent(self, agent_id: str, config: AgentConfig) -> AgentResponse:
        """Update agent configuration"""
        return await self.client.update_agent(agent_id, config)
    
    async def delete_agent(self, agent_id: str) -> bool:
        """Delete an agent"""
        return await self.client.delete_agent(agent_id)
