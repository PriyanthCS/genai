
import sqlite3

DB_NAME = "chats.db"


# ==================================================
# DATABASE CONNECTION
# ==================================================

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    # Enable foreign key support
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# ==================================================
# INITIALIZE DATABASE
# ==================================================

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Create chats table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chats (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create messages table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (chat_id)
            REFERENCES chats(id)
            ON DELETE CASCADE
        )
    """)

    # Migrate existing database by adding deleted_at
    columns = [
        row["name"]
        for row in cursor.execute(
            "PRAGMA table_info(chats)"
        ).fetchall()
    ]

    if "deleted_at" not in columns:
        cursor.execute("""
            ALTER TABLE chats
            ADD COLUMN deleted_at TEXT
        """)

    conn.commit()
    conn.close()


# ==================================================
# CREATE CHAT
# ==================================================

def create_chat(chat_id, title="New Chat"):
    conn = get_connection()

    conn.execute("""
        INSERT INTO chats (id, title)
        VALUES (?, ?)
    """, (chat_id, title))

    conn.commit()
    conn.close()


# ==================================================
# GET ACTIVE CHATS
# ==================================================

def get_chats():
    conn = get_connection()

    cursor = conn.execute("""
        SELECT *
        FROM chats
        WHERE deleted_at IS NULL
        ORDER BY created_at DESC
    """)

    chats = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return chats


# ==================================================
# UPDATE CHAT TITLE
# ==================================================

def update_chat_title(chat_id, title):
    conn = get_connection()

    conn.execute("""
        UPDATE chats
        SET title = ?
        WHERE id = ?
        AND deleted_at IS NULL
    """, (title, chat_id))

    conn.commit()
    conn.close()


# ==================================================
# SAVE MESSAGE
# ==================================================

def save_message(chat_id, role, content):
    conn = get_connection()

    conn.execute("""
        INSERT INTO messages (chat_id, role, content)
        SELECT id, ?, ?
        FROM chats
        WHERE id = ?
        AND deleted_at IS NULL
    """, (role, content, chat_id))

    conn.commit()
    conn.close()


# ==================================================
# GET CHAT MESSAGES
# ==================================================

def get_messages(chat_id):
    conn = get_connection()

    cursor = conn.execute("""
        SELECT messages.role,
               messages.content,
               messages.created_at
        FROM messages
        JOIN chats
            ON chats.id = messages.chat_id
        WHERE messages.chat_id = ?
        AND chats.deleted_at IS NULL
        ORDER BY messages.id ASC
    """, (chat_id,))

    messages = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return messages


# ==================================================
# MOVE CHAT TO RECYCLE BIN
# ==================================================

def delete_chat(chat_id):
    conn = get_connection()

    conn.execute("""
        UPDATE chats
        SET deleted_at = CURRENT_TIMESTAMP
        WHERE id = ?
        AND deleted_at IS NULL
    """, (chat_id,))

    conn.commit()
    conn.close()


# ==================================================
# GET DELETED CHATS
# ==================================================

def get_deleted_chats():
    conn = get_connection()

    cursor = conn.execute("""
        SELECT *
        FROM chats
        WHERE deleted_at IS NOT NULL
        ORDER BY deleted_at DESC
    """)

    chats = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return chats


# ==================================================
# RESTORE CHAT
# ==================================================

def restore_chat(chat_id):
    conn = get_connection()

    conn.execute("""
        UPDATE chats
        SET deleted_at = NULL
        WHERE id = ?
        AND deleted_at IS NOT NULL
    """, (chat_id,))

    conn.commit()
    conn.close()


# ==================================================
# PERMANENTLY DELETE CHAT
# ==================================================

def permanently_delete_chat(chat_id):
    conn = get_connection()

    conn.execute("""
        DELETE FROM chats
        WHERE id = ?
        AND deleted_at IS NOT NULL
    """, (chat_id,))

    # Associated messages are deleted by ON DELETE CASCADE.
    conn.commit()
    conn.close()


# ==================================================
# AUTOMATICALLY DELETE CHATS AFTER 30 DAYS
# ==================================================

def permanently_delete_expired_chats():
    conn = get_connection()

    conn.execute("""
        DELETE FROM chats
        WHERE deleted_at IS NOT NULL
        AND datetime(deleted_at) <= datetime('now', '-30 days')
    """)

    conn.commit()
    conn.close()
