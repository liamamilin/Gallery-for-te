-- Mini Chinook-style music store (multi-table fixture for NL→SQL Agent).
PRAGMA foreign_keys = ON;

CREATE TABLE Artist (
  ArtistId INTEGER PRIMARY KEY,
  Name NVARCHAR(120) NOT NULL
);

CREATE TABLE Album (
  AlbumId INTEGER PRIMARY KEY,
  Title NVARCHAR(160) NOT NULL,
  ArtistId INTEGER NOT NULL,
  FOREIGN KEY (ArtistId) REFERENCES Artist(ArtistId)
);

CREATE TABLE Genre (
  GenreId INTEGER PRIMARY KEY,
  Name NVARCHAR(120) NOT NULL
);

CREATE TABLE Track (
  TrackId INTEGER PRIMARY KEY,
  Name NVARCHAR(200) NOT NULL,
  AlbumId INTEGER NOT NULL,
  GenreId INTEGER NOT NULL,
  Milliseconds INTEGER NOT NULL,
  FOREIGN KEY (AlbumId) REFERENCES Album(AlbumId),
  FOREIGN KEY (GenreId) REFERENCES Genre(GenreId)
);

INSERT INTO Artist (ArtistId, Name) VALUES
  (1, 'AC/DC'),
  (2, 'Accept'),
  (3, 'Aerosmith');

INSERT INTO Album (AlbumId, Title, ArtistId) VALUES
  (1, 'For Those About To Rock We Salute You', 1),
  (2, 'Let There Be Rock', 1),
  (3, 'Balls to the Wall', 2),
  (4, 'Restless and Wild', 2),
  (5, 'Big Ones', 3);

INSERT INTO Genre (GenreId, Name) VALUES
  (1, 'Rock'),
  (2, 'Metal');

INSERT INTO Track (TrackId, Name, AlbumId, GenreId, Milliseconds) VALUES
  (1, 'For Those About To Rock (We Salute You)', 1, 1, 343719),
  (2, 'Put The Finger On You', 1, 1, 205662),
  (3, 'Go Down', 2, 1, 331180),
  (4, 'Dog Eat Dog', 2, 1, 215196),
  (5, 'Balls to the Wall', 3, 2, 342562),
  (6, 'Restless and Wild', 4, 2, 252051),
  (7, 'Walk This Way', 5, 1, 221226);
