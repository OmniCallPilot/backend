from typing import Optional
from supabase import Client, create_client
from core.config import settings

# Singleton Supabase client instance
_supabase_client: Optional[Client] = None


def get_supabase_client() -> Client:
    """Get or create Supabase client instance (singleton pattern)"""
    global _supabase_client
    
    if _supabase_client is None:
        _supabase_client = create_client(
            settings.supabase_url,
            settings.supabase_service_role_key
        )
    
    return _supabase_client


def get_supabase_client_anon() -> Client:
    """Get Supabase client with anon key (for public operations)"""
    return create_client(
        settings.supabase_url,
        settings.supabase_key
    )


def reset_supabase_client():
    """Reset Supabase client (useful for testing)"""
    global _supabase_client
    _supabase_client = None
