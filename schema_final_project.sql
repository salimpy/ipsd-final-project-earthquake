-- 1. Clean Fact Table (Level Event)
CREATE TABLE IF NOT EXISTS public.fp_earthquakes_clean (
    id TEXT PRIMARY KEY,
    magnitude DOUBLE PRECISION NOT NULL,
    place TEXT NOT NULL,
    region_country TEXT NOT NULL,
    event_time_utc TIMESTAMPTZ NOT NULL,
    event_date_utc DATE NOT NULL,
    event_hour_utc INTEGER NOT NULL,
    day_of_week_utc TEXT NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    depth_km DOUBLE PRECISION NOT NULL,
    magnitude_category TEXT NOT NULL,
    depth_category TEXT NOT NULL,
    magnitude_type TEXT,
    alert TEXT,
    tsunami INTEGER,
    significance INTEGER,
    event_type TEXT,
    ingested_run_id TEXT,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_fp_eq_event_time ON public.fp_earthquakes_clean (event_time_utc DESC);
CREATE INDEX IF NOT EXISTS idx_fp_eq_region ON public.fp_earthquakes_clean (region_country);
CREATE INDEX IF NOT EXISTS idx_fp_eq_categories ON public.fp_earthquakes_clean (magnitude_category, depth_category);

-- 2. Quarantine Table (Record Ditolak + Alasan Penolakan)
CREATE TABLE IF NOT EXISTS public.fp_earthquakes_quarantine (
    quarantine_id BIGSERIAL PRIMARY KEY,
    run_id TEXT NOT NULL,
    raw_id TEXT,
    magnitude DOUBLE PRECISION,
    place TEXT,
    event_time_utc TIMESTAMPTZ,
    longitude DOUBLE PRECISION,
    latitude DOUBLE PRECISION,
    depth_km DOUBLE PRECISION,
    rejection_reason TEXT NOT NULL,
    quarantined_at TIMESTAMPTZ DEFAULT NOW()
);

-- 3. Summary Table: Kategori Magnitudo
CREATE TABLE IF NOT EXISTS public.fp_summary_magnitude (
    magnitude_category TEXT PRIMARY KEY,
    total_events BIGINT,
    average_magnitude DOUBLE PRECISION,
    maximum_magnitude DOUBLE PRECISION,
    average_depth_km DOUBLE PRECISION,
    tsunami_count BIGINT,
    generated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 4. Summary Table: Kategori Kedalaman
CREATE TABLE IF NOT EXISTS public.fp_summary_depth (
    depth_category TEXT PRIMARY KEY,
    total_events BIGINT,
    average_magnitude DOUBLE PRECISION,
    maximum_magnitude DOUBLE PRECISION,
    average_depth_km DOUBLE PRECISION,
    tsunami_count BIGINT,
    generated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 5. Summary Table: Tren Harian & Per Jam UTC
CREATE TABLE IF NOT EXISTS public.fp_summary_temporal (
    event_date_utc DATE NOT NULL,
    event_hour_utc INTEGER NOT NULL,
    day_of_week_utc TEXT NOT NULL,
    total_events BIGINT,
    average_magnitude DOUBLE PRECISION,
    maximum_magnitude DOUBLE PRECISION,
    generated_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (event_date_utc, event_hour_utc)
);

-- 6. Summary Table: Negara / Wilayah
CREATE TABLE IF NOT EXISTS public.fp_summary_region (
    region_country TEXT PRIMARY KEY,
    total_events BIGINT,
    average_magnitude DOUBLE PRECISION,
    maximum_magnitude DOUBLE PRECISION,
    average_depth_km DOUBLE PRECISION,
    tsunami_count BIGINT,
    avg_significance DOUBLE PRECISION,
    generated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 7. Tabel Audit Eksekusi Pipeline
CREATE TABLE IF NOT EXISTS public.fp_pipeline_run_audit (
    run_id TEXT PRIMARY KEY,
    window_start_utc TIMESTAMPTZ NOT NULL,
    window_end_utc TIMESTAMPTZ NOT NULL,
    raw_count INTEGER NOT NULL,
    clean_count INTEGER NOT NULL,
    rejected_count INTEGER NOT NULL,
    execution_duration_sec DOUBLE PRECISION NOT NULL,
    status TEXT NOT NULL,
    executed_at TIMESTAMPTZ DEFAULT NOW()
);