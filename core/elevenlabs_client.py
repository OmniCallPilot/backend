from typing import Optional, Dict, Any, List
import httpx
from elevenlabs import ElevenLabs, ConversationalConfig
from elevenlabs.types import (
    AgentConfig as SDKAgentConfig,
    ConversationConfig as SDKConversationConfig,
    PromptAgentApiModelOutput
)
from core.config import settings
from schemas.agent import (
    AgentConfig,
    AgentResponse,
    CallResponse
)


class ElevenLabsClient:
    """Enhanced client for ElevenLabs Conversational AI SDK with agent management"""
    
    def __init__(self):
        # Strip whitespace from API key to avoid issues
        api_key = settings.elevenlabs_api_key.strip() if settings.elevenlabs_api_key else None
        
        if not api_key:
            raise ValueError("ELEVENLABS_API_KEY is not set in environment variables")
        
        self.api_key = api_key
        self.client = ElevenLabs(api_key=api_key)
        self.base_url = "https://api.elevenlabs.io/v1"
        self.timeout = 30.0
    
    def _get_headers(self) -> Dict[str, str]:
        """Get standard API headers"""
        return {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json"
        }
    
    # Agent Management Methods (using SDK)
    
    async def create_agent(self, config: AgentConfig) -> AgentResponse:
        """
        Create a new agent with configuration using the official SDK
        
        Args:
            config: Agent configuration
            
        Returns:
            AgentResponse with agent details
        """
        # Build conversation config
        conversation_config_obj = SDKConversationConfig()
        
        # Build agent config for SDK with required first_message
        # Use a default greeting if not provided in instructions
        first_message = "Hello! How can I help you today?"
        if config.instructions:
            # Extract a simple greeting from instructions or use default
            first_message = "Hello! How can I assist you?"
        
        agent_config = SDKAgentConfig(
            first_message=first_message,
            language=config.language.code,
            voice_id=config.voice.voice_id,
            prompt=PromptAgentApiModelOutput(prompt=config.instructions) if config.instructions else None
        )
        
        conversation_config = ConversationalConfig(
            agent=agent_config,
            conversation=conversation_config_obj
        )
        
        response = self.client.conversational_ai.agents.create(
            conversation_config=conversation_config,
            name=config.name
        )
        
        return AgentResponse(
            agent_id=response.agent_id,
            name=response.name,
            instructions=config.instructions,
            voice_id=config.voice.voice_id,
            language=config.language.code,
            created_at=getattr(response, 'created_at', None),
            updated_at=getattr(response, 'updated_at', None),
            metadata=getattr(response, 'metadata', None)
        )
    
    async def get_agent(self, agent_id: str) -> AgentResponse:
        """Get agent details by ID using SDK"""
        response = self.client.conversational_ai.agents.get(agent_id=agent_id)
        
        return AgentResponse(
            agent_id=response.agent_id,
            name=response.name,
            instructions=getattr(response, 'instructions', ''),
            voice_id=getattr(response, 'voice_id', None),
            language=getattr(response, 'language', None),
            created_at=getattr(response, 'created_at', None),
            updated_at=getattr(response, 'updated_at', None),
            metadata=getattr(response, 'metadata', None)
        )
    
    async def list_agents(self) -> List[AgentResponse]:
        """List all agents using SDK"""
        response = self.client.conversational_ai.agents.list()
        
        agents = []
        for agent in response.agents:
            agents.append(AgentResponse(
                agent_id=agent.agent_id,
                name=agent.name,
                instructions=getattr(agent, 'instructions', ''),
                voice_id=getattr(agent, 'voice_id', None),
                language=getattr(agent, 'language', None),
                created_at=getattr(agent, 'created_at', None),
                updated_at=getattr(agent, 'updated_at', None),
                metadata=getattr(agent, 'metadata', None)
            ))
        
        return agents
    
    async def update_agent(self, agent_id: str, config: AgentConfig) -> AgentResponse:
        """Update agent configuration using SDK"""
        # Build conversation config
        conversation_config_obj = SDKConversationConfig()
        
        # Build agent config with required first_message
        first_message = "Hello! How can I help you today?"
        if config.instructions:
            first_message = "Hello! How can I assist you?"
        
        agent_config = SDKAgentConfig(
            first_message=first_message,
            language=config.language.code,
            voice_id=config.voice.voice_id,
            prompt=PromptAgentApiModelOutput(prompt=config.instructions) if config.instructions else None
        )
        
        conversation_config = ConversationalConfig(
            agent=agent_config,
            conversation=conversation_config_obj
        )
        
        response = self.client.conversational_ai.agents.update(
            agent_id=agent_id,
            conversation_config=conversation_config,
            name=config.name
        )
        
        return AgentResponse(
            agent_id=response.agent_id,
            name=response.name,
            instructions=config.instructions,
            voice_id=config.voice.voice_id,
            language=config.language.code,
            created_at=getattr(response, 'created_at', None),
            updated_at=getattr(response, 'updated_at', None),
            metadata=getattr(response, 'metadata', None)
        )
    
    async def delete_agent(self, agent_id: str) -> bool:
        """Delete an agent using SDK"""
        try:
            self.client.conversational_ai.agents.delete(agent_id=agent_id)
            return True
        except Exception:
            return False
    
    # Knowledge Base Methods (using SDK)
    
    async def upload_knowledge_base_document(
        self,
        agent_id: str,
        file_path: str,
        name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Upload a document to agent's knowledge base using SDK
        
        Args:
            agent_id: Agent ID
            file_path: Path to document file
            name: Optional document name
            
        Returns:
            Document metadata
        """
        with open(file_path, "rb") as f:
            response = self.client.conversational_ai.agents.knowledge_base.add_to_knowledge_base(
                agent_id=agent_id,
                file=f,
                file_name=name or file_path.split("/")[-1]
            )
            return response.model_dump() if hasattr(response, 'model_dump') else dict(response)
    
    async def list_knowledge_base_documents(self, agent_id: str) -> List[Dict[str, Any]]:
        """List all documents in agent's knowledge base using SDK"""
        response = self.client.conversational_ai.agents.knowledge_base.get_knowledge_base(
            agent_id=agent_id
        )
        
        documents = getattr(response, 'documents', [])
        return [doc.model_dump() if hasattr(doc, 'model_dump') else dict(doc) for doc in documents]
    
    async def delete_knowledge_base_document(
        self,
        agent_id: str,
        document_id: str
    ) -> bool:
        """Delete a document from knowledge base using SDK"""
        try:
            self.client.conversational_ai.agents.knowledge_base.delete_document(
                agent_id=agent_id,
                document_id=document_id
            )
            return True
        except Exception:
            return False
    
    # Call Methods (using HTTP - SDK doesn't fully support call initiation yet)
    
    async def initiate_call(
        self,
        phone_number: str,
        agent_id: Optional[str] = None,
        agent_config: Optional[Dict[str, Any]] = None,
        context: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> CallResponse:
        """
        Initiate an outbound call using HTTP API
        (SDK doesn't fully support call initiation, so we use HTTP)
        
        Args:
            phone_number: Target phone number (E.164 format)
            agent_id: Pre-configured agent ID (preferred)
            agent_config: Inline agent config (if no agent_id) - deprecated
            context: Additional context for the call
            metadata: Call metadata
            
        Returns:
            CallResponse with call details
        """
        if not agent_id and not agent_config:
            raise ValueError("Either agent_id or agent_config must be provided")
        
        url = f"{self.base_url}/calls"
        
        payload = {
            "phone_number": phone_number
        }
        
        if agent_id:
            payload["agent_id"] = agent_id
        elif agent_config:
            payload["agent_config"] = agent_config
        
        if context:
            payload["context"] = context
        
        if metadata:
            payload["metadata"] = metadata
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                url,
                headers=self._get_headers(),
                json=payload
            )
            response.raise_for_status()
            data = response.json()
            
            return CallResponse(
                call_id=data.get("call_id") or data.get("id"),
                status=data.get("status", "initiated"),
                agent_id=agent_id,
                phone_number=phone_number,
                created_at=data.get("created_at"),
                metadata=metadata
            )
    
    async def get_call_status(self, call_id: str) -> CallResponse:
        """Get the status of a call using HTTP"""
        url = f"{self.base_url}/calls/{call_id}"
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(url, headers=self._get_headers())
            response.raise_for_status()
            data = response.json()
            
            return CallResponse(
                call_id=data.get("call_id") or data.get("id"),
                status=data.get("status", "unknown"),
                agent_id=data.get("agent_id"),
                phone_number=data.get("phone_number"),
                created_at=data.get("created_at"),
                metadata=data.get("metadata")
            )
    
    async def end_call(self, call_id: str) -> CallResponse:
        """End an active call using HTTP"""
        url = f"{self.base_url}/calls/{call_id}/end"
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, headers=self._get_headers())
            response.raise_for_status()
            data = response.json()
            
            return CallResponse(
                call_id=call_id,
                status="ended",
                agent_id=data.get("agent_id"),
                phone_number=data.get("phone_number"),
                created_at=None,
                metadata=None
            )
    
    async def get_call_transcript(self, call_id: str) -> Dict[str, Any]:
        """Get call transcript using HTTP"""
        url = f"{self.base_url}/calls/{call_id}/transcript"
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(url, headers=self._get_headers())
            response.raise_for_status()
            return response.json()
    
    async def stream_call_events(self, call_id: str):
        """Stream real-time call events (SSE)"""
        url = f"{self.base_url}/calls/{call_id}/events"
        
        async with httpx.AsyncClient(timeout=None) as client:
            async with client.stream("GET", url, headers=self._get_headers()) as response:
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        yield line[6:]
