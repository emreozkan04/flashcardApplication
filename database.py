import sqlite3
from typing import List, Optional
from dataclasses import dataclass

@dataclass
class Flashcard:
    id: int
    word: str
    meaning: str
    example: str = ""
    part_of_speech: str = ""
    favorite: bool = False

class DatabaseManager:
    def __init__(self, db_name: str = "flashcards.db"):
        self.db_name = db_name
        self._setup_tables()

    def _execute(self, query: str, params: tuple = (), fetch: bool = False, fetchall: bool = False):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            if fetchall:
                return cursor.fetchall()
            if fetch:
                return cursor.fetchone()
            conn.commit()

    def _setup_tables(self):
        self._execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        ''')
        self._execute('''
            CREATE TABLE IF NOT EXISTS flashcards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                word TEXT NOT NULL,
                meaning TEXT NOT NULL,
                example TEXT,
                part_of_speech TEXT,
                favorite BOOLEAN DEFAULT 0,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')
        self._seed_initial_data()

    def _seed_initial_data(self):
        if not self.get_user_cards(1): 
            self.create_user("admin", "admin123")
            initial_cards = [
                (1, "die Zeitung", "newspaper", "Ich lese jeden Morgen die Zeitung.", "noun", 0),
                (1, "der Bahnhof", "train station", "Der Zug fährt in zehn Minuten vom Bahnhof ab.", "noun", 1),
                (1, "erfolgreich", "successful", "Das Projekt war sehr erfolgreich.", "adjective", 0)
            ]
            for card in initial_cards:
                self._execute(
                    "INSERT INTO flashcards (user_id, word, meaning, example, part_of_speech, favorite) VALUES (?, ?, ?, ?, ?, ?)",
                    card
                )

    def create_user(self, username: str, password: str) -> bool:
        try:
            self._execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            return True
        except sqlite3.IntegrityError:
            return False

    def authenticate(self, username: str, password: str) -> Optional[int]:
        result = self._execute(
            "SELECT id FROM users WHERE username = ? AND password = ?", 
            (username, password), fetch=True
        )
        return result[0] if result else None

    def get_user_cards(self, user_id: int) -> List[Flashcard]:
        rows = self._execute(
            "SELECT id, word, meaning, example, part_of_speech, favorite FROM flashcards WHERE user_id = ?",
            (user_id,), fetchall=True
        )
        return [Flashcard(r[0], r[1], r[2], r[3], r[4], bool(r[5])) for r in rows]

    def insert_flashcard(self, user_id: int, card: Flashcard) -> int:
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO flashcards (user_id, word, meaning, example, part_of_speech, favorite) VALUES (?, ?, ?, ?, ?, ?)",
                (user_id, card.word, card.meaning, card.example, card.part_of_speech, card.favorite)
            )
            conn.commit()
            return cursor.lastrowid
    
    def toggle_favorite(self, card_id: int, status: bool):
        self._execute("UPDATE flashcards SET favorite = ? WHERE id = ?", (status, card_id))