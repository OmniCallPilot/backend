from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load .env file before creating settings
load_dotenv()


class Settings(BaseSettings):
    app_name: str = "CallPilot"
    debug: bool = True
    environment: str = "development"
    
    # Database (Supabase)
    supabase_url: str
    supabase_key: str  # Anon key for public operations
    supabase_service_role_key: str  # Service role key for admin operations
    
    # External APIs
    google_places_api_key: str
    elevenlabs_api_key: str
    
    # ElevenLabs Agent Configuration
    elevenlabs_default_agent_id: Optional[str] = None
    elevenlabs_default_voice_id: str = "21m00Tcm4TlvDq8ikWAM"
    elevenlabs_webhook_url: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields in .env that aren't in the model


settings = Settings()
