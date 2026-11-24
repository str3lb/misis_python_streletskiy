PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS genres (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE CHECK (length(trim(name)) > 0)
);

CREATE TABLE IF NOT EXISTS movies (
    id INTEGER PRIMARY KEY,
    genre_id INTEGER NOT NULL REFERENCES genres(id),
    title TEXT NOT NULL CHECK (length(trim(title)) > 0),
    release_year INTEGER NOT NULL CHECK (release_year BETWEEN 1888 AND 2026),
    media_type TEXT NOT NULL CHECK (media_type IN ('Фильм', 'Сериал')),
    watched INTEGER NOT NULL DEFAULT 0 CHECK (watched IN (0, 1))
);