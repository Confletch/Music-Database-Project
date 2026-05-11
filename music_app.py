import os # imported to check if database files exist
import sqlite3 # imported to interact with the SQLite database
from datetime import datetime # imported to handle timestamps for listening history records

DB_NAME = "music_app.db" # database file name
SCHEMA_FILE = "music_schema_final.sql" # SQL file for creating tables
INSERT_FILE = "music_inserts_final.sql" # SQL file for inserting starter data into the database

# creates and returns a connection to the database
def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

# sets up the database and loads data (if it doesn't exist yet)
def initialize_database():
    """Create the database tables and load starter data if needed."""
    needs_seed = not os.path.exists(DB_NAME)
    conn = get_connection()

    with open(SCHEMA_FILE, "r", encoding="utf-8") as file:
        conn.executescript(file.read())

    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM artists;")
    artist_count = cursor.fetchone()[0]

    if needs_seed or artist_count == 0:
        with open(INSERT_FILE, "r", encoding="utf-8") as file:
            conn.executescript(file.read())

    conn.commit()
    conn.close()

# prints query results into a clean table format
def show_table(headers, rows):
    if not rows:
        print("\nNo results found.")
        return

    widths = [len(header) for header in headers]

    for row in rows:
        for i, value in enumerate(row):
            widths[i] = max(widths[i], len(str(value)))

    separator = "+-" + "-+-".join("-" * width for width in widths) + "-+"
    header_line = "| " + " | ".join(headers[i].ljust(widths[i]) for i in range(len(headers))) + " |"

    print("\n" + separator)
    print(header_line)
    print(separator)

    for row in rows:
        print("| " + " | ".join(str(row[i]).ljust(widths[i]) for i in range(len(row))) + " |")

    print(separator)

# runs SELECT query and returns results
def fetch_rows(query, params=()):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query, params)
    rows = [tuple(row) for row in cursor.fetchall()]
    conn.close()
    return rows

# runs INSERT/UPDATE/DELETE queries
def execute_change(query, params=()):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query, params)
    conn.commit()
    conn.close()

# prints for the main menu options
def print_main_menu():
    print("\nMy Music Database v0.3")
    print("\nWhat do you want to do?")
    print("(1) Print information in the database")
    print("(2) Search for songs")
    print("(3) Display albums associated with a specific artist")
    print("(4) Display listening history records")
    print("(5) Add a new artist")
    print("(6) Add a new album")
    print("(7) Add a new song")
    print("(8) Add a listening history record")
    print("(9) Exit")

# prints for the information menu option
def print_information_menu():
    print("\nPrint information in the database")
    print("(1) Artists")
    print("(2) Albums")
    print("(3) Songs")

# prints for search options of songs
def search_menu():
    print("\nSearch for songs")
    print("(1) By title")
    print("(2) By artist name")

# displays all artists
def display_artists():
    rows = fetch_rows(
        "SELECT artist_id, artist_name, genre FROM artists ORDER BY artist_name;"
    )
    show_table(["Artist ID", "Artist Name", "Genre"], rows)

# displays all albums
def display_albums():
    rows = fetch_rows(
        """
        SELECT albums.album_id, albums.album_title, artists.artist_name, albums.release_year
        FROM albums
        JOIN artists ON albums.artist_id = artists.artist_id
        ORDER BY albums.album_title;
        """
    )
    show_table(["Album ID", "Album Title", "Artist Name", "Release Year"], rows)

# displays all songs
def display_songs():
    rows = fetch_rows(
        """
        SELECT songs.song_id, songs.song_title, artists.artist_name, albums.album_title
        FROM songs
        JOIN artists ON songs.artist_id = artists.artist_id
        LEFT JOIN albums ON songs.album_id = albums.album_id
        ORDER BY songs.song_title;
        """
    )
    show_table(["Song ID", "Song Title", "Artist Name", "Album Title"], rows)

# searches for songs by title
def search_songs_by_title():
    title = input("Enter song title: ").strip()
    rows = fetch_rows(
        """
        SELECT songs.song_title, artists.artist_name, albums.album_title
        FROM songs
        JOIN artists ON songs.artist_id = artists.artist_id
        LEFT JOIN albums ON songs.album_id = albums.album_id
        WHERE songs.song_title LIKE ?
        ORDER BY songs.song_title;
        """,
        (f"%{title}%",),
    )
    show_table(["Song Title", "Artist Name", "Album Title"], rows)

# searches for songs by artist
def search_songs_by_artist():
    artist_name = input("Enter artist name: ").strip()
    rows = fetch_rows(
        """
        SELECT songs.song_title, artists.artist_name, albums.album_title
        FROM songs
        JOIN artists ON songs.artist_id = artists.artist_id
        LEFT JOIN albums ON songs.album_id = albums.album_id
        WHERE artists.artist_name LIKE ?
        ORDER BY songs.song_title;
        """,
        (f"%{artist_name}%",),
    )
    show_table(["Song Title", "Artist Name", "Album Title"], rows)

# displays albums associated with a specific artist
def display_albums_by_artist():
    artist_name = input("Enter artist name: ").strip()
    rows = fetch_rows(
        """
        SELECT albums.album_title, albums.release_year
        FROM albums
        JOIN artists ON albums.artist_id = artists.artist_id
        WHERE artists.artist_name LIKE ?
        ORDER BY albums.album_title;
        """,
        (f"%{artist_name}%",),
    )
    show_table(["Album Title", "Release Year"], rows)

# displays listening history records 
def display_listening_history():
    rows = fetch_rows(
        """
        SELECT listening_history.listen_id,
               songs.song_title,
               artists.artist_name,
               albums.album_title,
               listening_history.platform,
               listening_history.listen_timestamp
        FROM listening_history
        JOIN songs ON listening_history.song_id = songs.song_id
        JOIN artists ON songs.artist_id = artists.artist_id
        LEFT JOIN albums ON songs.album_id = albums.album_id
        ORDER BY listening_history.listen_timestamp DESC;
        """
    )
    show_table(
        ["Listen ID", "Song Title", "Artist Name", "Album Title", "Platform", "Listen Timestamp"],
        rows,
    )

# adds a new artist
def add_artist():
    artist_name = input("Artist name: ").strip()
    genre = input("Genre: ").strip()

    if not artist_name:
        print("Artist name cannot be empty.")
        return

    try:
        execute_change(
            "INSERT INTO artists (artist_name, genre) VALUES (?, ?);",
            (artist_name, genre),
        )
        print("\n** Artist Added **")
    except sqlite3.IntegrityError:
        print("That artist already exists.")

# helper functions to get IDs based on names/titles for artists, albums, and songs
def get_artist_id_by_name(artist_name):
    rows = fetch_rows(
        "SELECT artist_id FROM artists WHERE artist_name = ?;",
        (artist_name,),
    )
    if rows:
        return rows[0][0]
    return None

# helper functions to get IDs based on names/titles for artists, albums, and songs
def get_album_id_by_title(album_title):
    rows = fetch_rows(
        "SELECT album_id FROM albums WHERE album_title = ?;",
        (album_title,),
    )
    if rows:
        return rows[0][0]
    return None

# helper functions to get IDs based on names/titles for artists, albums, and songs
def get_song_id_by_title(song_title):
    rows = fetch_rows(
        "SELECT song_id FROM songs WHERE song_title = ?;",
        (song_title,),
    )
    if rows:
        return rows[0][0]
    return None

# adds a new album
def add_album():
    album_title = input("Album title: ").strip()
    artist_name = input("Artist name for this album: ").strip()
    release_year = input("Release year: ").strip()

    artist_id = get_artist_id_by_name(artist_name)
    if artist_id is None:
        print("Artist not found. Please add the artist first.")
        return

    year_value = int(release_year) if release_year else None

    execute_change(
        "INSERT INTO albums (album_title, artist_id, release_year) VALUES (?, ?, ?);",
        (album_title, artist_id, year_value),
    )
    print("\n** Album Added **")

# adds a new song
def add_song():
    song_title = input("Song title: ").strip()
    artist_name = input("Artist name for this song: ").strip()
    album_title = input("Album title for this song: ").strip()

    artist_id = get_artist_id_by_name(artist_name)
    if artist_id is None:
        print("Artist not found. Please add the artist first.")
        return

    album_id = get_album_id_by_title(album_title)
    if album_id is None:
        print("Album not found. Please add the album first.")
        return

    execute_change(
        "INSERT INTO songs (song_title, artist_id, album_id) VALUES (?, ?, ?);",
        (song_title, artist_id, album_id),
    )
    print("\n** Song Added **")

# adds a new listening history record
def add_listening_record():
    song_title = input("Song title for the listening record: ").strip()
    platform = input("Platform: ").strip()
    listen_timestamp = input("Listen timestamp (YYYY-MM-DD HH:MM:SS): ").strip()

    song_id = get_song_id_by_title(song_title)
    if song_id is None:
        print("Song not found. Please add the song first.")
        return

    if not listen_timestamp:
        listen_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    execute_change(
        "INSERT INTO listening_history (song_id, platform, listen_timestamp) VALUES (?, ?, ?);",
        (song_id, platform, listen_timestamp),
    )
    print("\n** Listening History Record Added **")

# handles the print information menu and calls the appropriate display functions
def handle_print_information():
    print_information_menu()
    choice = input("> ").strip()

    if choice == "1":
        display_artists()
    elif choice == "2":
        display_albums()
    elif choice == "3":
        display_songs()
    else:
        print("Invalid option.")

# handles the search songs menu and calls the appropriate search functions
def handle_search_songs():
    search_menu()
    choice = input("> ").strip()

    if choice == "1":
        search_songs_by_title()
    elif choice == "2":
        search_songs_by_artist()
    else:
        print("Invalid option.")

# main loop for running the program
def main():
    initialize_database()

    while True:
        print_main_menu()
        choice = input("> ").strip()

        if choice == "1":
            handle_print_information()
        elif choice == "2":
            handle_search_songs()
        elif choice == "3":
            display_albums_by_artist()
        elif choice == "4":
            display_listening_history()
        elif choice == "5":
            add_artist()
        elif choice == "6":
            add_album()
        elif choice == "7":
            add_song()
        elif choice == "8":
            add_listening_record()
        elif choice == "9":
            print("Exiting program...")
            break
        else:
            print("Invalid option. Please try again.")


if __name__ == "__main__":
    main()