PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    timezone TEXT NOT NULL DEFAULT 'America/Sao_Paulo',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS configurations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    target_glucose_mg_dl REAL NOT NULL CHECK (target_glucose_mg_dl > 0),
    sensitivity_mg_dl_per_u REAL NOT NULL CHECK (sensitivity_mg_dl_per_u > 0),
    default_ic_ratio_g_per_u REAL NOT NULL CHECK (default_ic_ratio_g_per_u > 0),
    iob_duration_hours REAL NOT NULL DEFAULT 4.0 CHECK (iob_duration_hours > 0 AND iob_duration_hours <= 12),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS period_settings (
    configuration_id INTEGER NOT NULL,
    period TEXT NOT NULL CHECK (period IN ('CAFÉ DA MANHÃ', 'COLAÇÃO', 'ALMOÇO', 'LANCHE', 'JANTAR', 'CEIA')),
    ic_ratio_g_per_u REAL NOT NULL CHECK (ic_ratio_g_per_u > 0),
    PRIMARY KEY (configuration_id, period),
    FOREIGN KEY (configuration_id) REFERENCES configurations(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS glucose_readings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    measured_at TEXT NOT NULL,
    glucose_mg_dl REAL NOT NULL CHECK (glucose_mg_dl > 0 AND glucose_mg_dl <= 1000),
    source TEXT NOT NULL DEFAULT 'manual' CHECK (source IN ('manual', 'sensor', 'import')),
    context TEXT,
    notes TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS foods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL DEFAULT 'manual',
    external_id TEXT,
    name TEXT NOT NULL,
    serving_description TEXT,
    carbohydrates_g REAL NOT NULL DEFAULT 0 CHECK (carbohydrates_g >= 0),
    protein_g REAL NOT NULL DEFAULT 0 CHECK (protein_g >= 0),
    fat_g REAL NOT NULL DEFAULT 0 CHECK (fat_g >= 0),
    fiber_g REAL NOT NULL DEFAULT 0 CHECK (fiber_g >= 0),
    calories_kcal REAL NOT NULL DEFAULT 0 CHECK (calories_kcal >= 0),
    fetched_at TEXT NOT NULL,
    UNIQUE (source, external_id)
);

CREATE TABLE IF NOT EXISTS meals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    consumed_at TEXT NOT NULL,
    period TEXT NOT NULL CHECK (period IN ('CAFÉ DA MANHÃ', 'COLAÇÃO', 'ALMOÇO', 'LANCHE', 'JANTAR', 'CEIA')),
    premeal_glucose_mg_dl REAL CHECK (premeal_glucose_mg_dl IS NULL OR (premeal_glucose_mg_dl > 0 AND premeal_glucose_mg_dl <= 1000)),
    notes TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS meal_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    meal_id INTEGER NOT NULL,
    food_id INTEGER NOT NULL,
    quantity REAL NOT NULL CHECK (quantity > 0),
    carbohydrates_g REAL NOT NULL DEFAULT 0 CHECK (carbohydrates_g >= 0),
    protein_g REAL NOT NULL DEFAULT 0 CHECK (protein_g >= 0),
    fat_g REAL NOT NULL DEFAULT 0 CHECK (fat_g >= 0),
    fiber_g REAL NOT NULL DEFAULT 0 CHECK (fiber_g >= 0),
    calories_kcal REAL NOT NULL DEFAULT 0 CHECK (calories_kcal >= 0),
    FOREIGN KEY (meal_id) REFERENCES meals(id) ON DELETE CASCADE,
    FOREIGN KEY (food_id) REFERENCES foods(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS insulin_applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    applied_at TEXT NOT NULL,
    units REAL NOT NULL CHECK (units > 0 AND units <= 200),
    insulin_type TEXT NOT NULL DEFAULT 'rapid' CHECK (insulin_type IN ('rapid', 'short', 'basal', 'other')),
    notes TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_glucose_user_time ON glucose_readings(user_id, measured_at);
CREATE INDEX IF NOT EXISTS idx_meals_user_time ON meals(user_id, consumed_at);
CREATE INDEX IF NOT EXISTS idx_insulin_user_time ON insulin_applications(user_id, applied_at);
CREATE INDEX IF NOT EXISTS idx_meal_items_meal ON meal_items(meal_id);
CREATE INDEX IF NOT EXISTS idx_foods_name ON foods(name);
