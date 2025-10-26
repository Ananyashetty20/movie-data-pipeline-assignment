
DROP TABLE IF EXISTS movie_genres;
DROP TABLE IF EXISTS ratings;
DROP TABLE IF EXISTS genres;
DROP TABLE IF EXISTS movies;

CREATE TABLE movies (
    movie_id        INTEGER PRIMARY KEY,
    title           TEXT NOT NULL,
    director        TEXT,
    release_year    INTEGER,
    plot            TEXT,
    imdb_rating     REAL,
    imdb_id         TEXT
);

CREATE TABLE genres (
    genre_id    INTEGER PRIMARY KEY,
    genre_name  TEXT UNIQUE NOT NULL
);

CREATE TABLE movie_genres (
    movie_id    INTEGER,
    genre_id    INTEGER,
    PRIMARY KEY (movie_id, genre_id),
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id),
    FOREIGN KEY (genre_id) REFERENCES genres(genre_id)
);

CREATE TABLE ratings (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id        INTEGER NOT NULL,
    movie_id       INTEGER,
    rating         REAL NOT NULL,
    rating_time    DATETIME,
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
);