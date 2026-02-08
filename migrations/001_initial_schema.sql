-- CallPilot Database Schema Migration
-- Run this in Supabase SQL Editor: https://supabase.com/dashboard/project/_/sql

-- Enable UUID extension (if needed)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================
-- Table: missions
-- ============================================
CREATE TABLE IF NOT EXISTS missions (
    id SERIAL PRIMARY KEY,
    mission_uuid TEXT UNIQUE,
    user_id TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    final_match_id INTEGER,
    total_calls INTEGER NOT NULL DEFAULT 0,
    completed_calls INTEGER NOT NULL DEFAULT 0,
    metadata TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE,
    
    CONSTRAINT missions_status_check CHECK (status IN ('pending', 'in_progress', 'completed', 'failed', 'cancelled'))
);

-- Indexes for missions
CREATE INDEX IF NOT EXISTS idx_missions_mission_uuid ON missions(mission_uuid);
CREATE INDEX IF NOT EXISTS idx_missions_user_id ON missions(user_id);
CREATE INDEX IF NOT EXISTS idx_missions_status ON missions(status);

-- ============================================
-- Table: call_instances
-- ============================================
CREATE TABLE IF NOT EXISTS call_instances (
    id SERIAL PRIMARY KEY,
    mission_id TEXT NOT NULL,
    provider_id TEXT,
    provider_name TEXT NOT NULL,
    provider_phone TEXT NOT NULL,
    provider_address TEXT,
    provider_rating DOUBLE PRECISION,
    provider_distance DOUBLE PRECISION,
    status TEXT NOT NULL DEFAULT 'initiated',
    call_sid TEXT,
    call_duration INTEGER,
    call_result TEXT,
    availability_status TEXT,
    score DOUBLE PRECISION,
    transcript_summary TEXT,
    notes TEXT,
    match_score DOUBLE PRECISION,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE,
    
    CONSTRAINT call_instances_status_check CHECK (status IN ('initiated', 'calling', 'completed', 'failed', 'cancelled')),
    CONSTRAINT call_instances_availability_check CHECK (availability_status IN ('available', 'unavailable', 'maybe', NULL))
);

-- Indexes for call_instances
CREATE INDEX IF NOT EXISTS idx_call_instances_mission_id ON call_instances(mission_id);
CREATE INDEX IF NOT EXISTS idx_call_instances_call_sid ON call_instances(call_sid);
CREATE INDEX IF NOT EXISTS idx_call_instances_status ON call_instances(status);
CREATE INDEX IF NOT EXISTS idx_call_instances_match_score ON call_instances(match_score);

-- Foreign key (optional, if you want referential integrity)
-- ALTER TABLE call_instances ADD CONSTRAINT fk_call_instances_mission 
--     FOREIGN KEY (mission_id) REFERENCES missions(mission_uuid) ON DELETE CASCADE;

-- ============================================
-- Table: providers
-- ============================================
CREATE TABLE IF NOT EXISTS providers (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    phone TEXT NOT NULL UNIQUE,
    email TEXT,
    rating DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    total_calls INTEGER NOT NULL DEFAULT 0,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE
);

-- Indexes for providers
CREATE INDEX IF NOT EXISTS idx_providers_phone ON providers(phone);
CREATE INDEX IF NOT EXISTS idx_providers_is_active ON providers(is_active);

-- ============================================
-- Table: appointments
-- ============================================
CREATE TABLE IF NOT EXISTS appointments (
    id SERIAL PRIMARY KEY,
    user_id TEXT NOT NULL,
    provider_name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    scheduled_time TIMESTAMP WITH TIME ZONE,
    call_sid TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE,
    
    CONSTRAINT appointments_status_check CHECK (status IN ('pending', 'scheduled', 'completed', 'cancelled'))
);

-- Indexes for appointments
CREATE INDEX IF NOT EXISTS idx_appointments_user_id ON appointments(user_id);
CREATE INDEX IF NOT EXISTS idx_appointments_status ON appointments(status);
CREATE INDEX IF NOT EXISTS idx_appointments_call_sid ON appointments(call_sid);

-- ============================================
-- Function: Update updated_at timestamp
-- ============================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers to auto-update updated_at
CREATE TRIGGER update_missions_updated_at BEFORE UPDATE ON missions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_call_instances_updated_at BEFORE UPDATE ON call_instances
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_providers_updated_at BEFORE UPDATE ON providers
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_appointments_updated_at BEFORE UPDATE ON appointments
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- Row Level Security (RLS) - Optional
-- Enable if you want to secure your tables
-- ============================================
-- ALTER TABLE missions ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE call_instances ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE providers ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE appointments ENABLE ROW LEVEL SECURITY;

-- Example RLS policy (adjust based on your auth setup):
-- CREATE POLICY "Users can view their own missions" ON missions
--     FOR SELECT USING (auth.uid()::text = user_id);
