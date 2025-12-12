-- PostgreSQL schema for Lo AI recommendation system.
-- Generated on 2025-12-12.

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    nickname VARCHAR(255) NOT NULL,
    age_group VARCHAR(50) NOT NULL,
    area VARCHAR(255) NOT NULL,
    transport_mode VARCHAR(100) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS spots (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    category_main VARCHAR(100),
    city VARCHAR(100),
    price_level INTEGER,
    intro_text TEXT,
    is_indoor BOOLEAN NOT NULL DEFAULT FALSE,
    is_outdoor BOOLEAN NOT NULL DEFAULT FALSE,
    is_date_spot BOOLEAN NOT NULL DEFAULT FALSE,
    is_family_friendly BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_spots_category_main ON spots(category_main);
CREATE INDEX IF NOT EXISTS idx_spots_city ON spots(city);

CREATE TABLE IF NOT EXISTS interactions (
    id BIGSERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    spot_id INTEGER NOT NULL REFERENCES spots(id) ON DELETE CASCADE,
    action_type VARCHAR(32) NOT NULL,
    dwell_time_sec DOUBLE PRECISION,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    score INTEGER NOT NULL,
    CONSTRAINT interactions_action_type_check CHECK (action_type <> '')
);

CREATE INDEX IF NOT EXISTS idx_interactions_user_id ON interactions(user_id);
CREATE INDEX IF NOT EXISTS idx_interactions_spot_id ON interactions(spot_id);
CREATE INDEX IF NOT EXISTS idx_interactions_timestamp ON interactions(timestamp);
CREATE INDEX IF NOT EXISTS idx_interactions_user_timestamp ON interactions(user_id, timestamp);

CREATE TABLE IF NOT EXISTS favorites (
    id BIGSERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    spot_id INTEGER NOT NULL REFERENCES spots(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_favorites_user_spot UNIQUE (user_id, spot_id)
);

CREATE INDEX IF NOT EXISTS idx_favorites_user_id ON favorites(user_id);
CREATE INDEX IF NOT EXISTS idx_favorites_spot_id ON favorites(spot_id);

CREATE TABLE IF NOT EXISTS context_logs (
    id BIGSERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    event_type VARCHAR(100) NOT NULL,
    context JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_context_logs_user_id ON context_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_context_logs_created_at ON context_logs(created_at);

CREATE TABLE IF NOT EXISTS spot_vectors (
    spot_id INTEGER PRIMARY KEY REFERENCES spots(id) ON DELETE CASCADE,
    vector JSONB NOT NULL,
    distance_km DOUBLE PRECISION,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_spot_vectors_spot_id ON spot_vectors(spot_id);

CREATE TABLE IF NOT EXISTS user_vectors (
    user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    vector JSONB NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_spot_vectors_distance ON spot_vectors(distance_km);
