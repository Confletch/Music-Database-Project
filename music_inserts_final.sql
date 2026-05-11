-- music_inserts_final.sql
-- Sample test data for Personal Music Listening Database

INSERT INTO artists (artist_name, genre) VALUES
('Kanye West', 'Hip-Hop'),
('Maroon 5', 'Pop'),
('Sublime', 'Alternative'),
('Radiohead', 'Alternative'),
('Ella Langley', 'Country');

INSERT INTO albums (album_title, artist_id, release_year) VALUES
('MBDTF', 1, 2010),
('It Wont Be Soon Before Long', 2, 2007),
('40oz. to Freedom', 3, 1992),
('Pablo Honey', 4, 1993),
('Choosin Texas - Single', 5, 2024);

INSERT INTO songs (song_title, artist_id, album_id) VALUES
('Runaway', 1, 1),
('Wont Go Home Without You', 2, 2),
('Badfish', 3, 3),
('Creep', 4, 4),
('Choosin Texas', 5, 5);

INSERT INTO listening_history (song_id, platform, listen_timestamp) VALUES
(1, 'Apple Music', '2026-01-23 12:47:00'),
(2, 'Apple Music', '2026-01-23 12:50:00'),
(3, 'Apple Music', '2026-01-23 12:52:00'),
(4, 'Apple Music', '2026-01-23 12:53:00'),
(5, 'Apple Music', '2026-01-23 12:54:00');
