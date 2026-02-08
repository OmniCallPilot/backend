from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class VoiceConfig(BaseModel):
    """Voice configuration for agent"""
    voice_id: str = Field(..., description="ElevenLabs voice ID")
    stability: float = Field(0.5, ge=0.0, le=1.0, description="Voice stability")
    similarity_boost: float = Field(0.75, ge=0.0, le=1.0, description="Voice similarity boost")
    style: Optional[float] = Field(None, ge=0.0, le=1.0, description="Voice style")


class LanguageConfig(BaseModel):
    """Language configuration"""
    code: str = Field("en", description="Language code (ISO 639-1)")
    accent: Optional[str] = Field(None, description="Accent/dialect preference")


class AgentBehavior(BaseModel):
    """Agent behavior configuration"""
    conversation_style: str = Field("professional", description="Conversation style")
    response_length: str = Field("balanced", description="Response length: brief, balanced, detailed")
    allow_interruptions: bool = Field(True, description="Allow user interruptions")
    silence_timeout_seconds: int = Field(3, ge=1, le=10, description="Silence timeout")
    max_conversation_duration: Optional[int] = Field(600, ge=60, description="Max duration in seconds")


class KnowledgeBaseConfig(BaseModel):
    """Knowledge base configuration"""
    enabled: bool = Field(False, description="Enable knowledge base")
    document_ids: List[str] = Field(default_factory=list, description="Document IDs in knowledge base")


class ToolConfig(BaseModel):
    """Tool/function configuration for agent"""
    name: str = Field(..., description="Tool name")
    description: str = Field(..., description="Tool description")
    type: str = Field("function", description="Tool type")
    endpoint: Optional[str] = Field(None, description="Webhook endpoint for tool calls")
    parameters: Optional[Dict[str, Any]] = Field(None, description="Tool parameters schema")


class LLMConfig(BaseModel):
    """LLM configuration"""
    model: str = Field("gpt-4", description="LLM model name")
    temperature: float = Field(0.7, ge=0.0, le=2.0, description="Temperature")
    max_tokens: int = Field(1000, ge=100, le=4000, description="Max tokens")


class AgentConfig(BaseModel):
    """Complete agent configuration"""
    name: str = Field(..., description="Agent name")
    instructions: str = Field(..., description="Agent system instructions")
    voice: VoiceConfig = Field(..., description="Voice configuration")
    language: LanguageConfig = Field(default_factory=LanguageConfig, description="Language config")
    behavior: AgentBehavior = Field(default_factory=AgentBehavior, description="Behavior config")
    knowledge_base: Optional[KnowledgeBaseConfig] = Field(None, description="Knowledge base config")
    tools: Optional[List[ToolConfig]] = Field(None, description="Tools configuration")
    llm: Optional[LLMConfig] = Field(None, description="LLM configuration")


class AgentCreate(BaseModel):
    """Request to create an agent"""
    config: AgentConfig


class AgentUpdate(BaseModel):
    """Request to update an agent"""
    config: AgentConfig


class AgentResponse(BaseModel):
    """Agent response from API"""
    agent_id: str = Field(..., alias="id")
    name: str
    instructions: str
    voice_id: Optional[str] = None
    language: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class CallInitiateRequest(BaseModel):
    """Request to initiate a call"""
    phone_number: str = Field(..., description="Target phone number (E.164 format)")
    agent_id: Optional[str] = Field(None, description="Pre-configured agent ID")
    agent_config: Optional[Dict[str, Any]] = Field(None, description="Inline agent config (if no agent_id)")
    context: Optional[str] = Field(None, description="Additional context for the call")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Call metadata")


class CallResponse(BaseModel):
    """Call response from API"""
    call_id: str = Field(..., alias="id")
    status: str
    agent_id: Optional[str] = None
    phone_number: Optional[str] = None
    created_at: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
