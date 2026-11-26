from database import connect_db


class NoteManager:

    def add_note(self, title, content, category):
        connection = connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO notes (title, content, category)
            VALUES (?, ?, ?)
        """, (title, content, category))

        connection.commit()
        note_id = cursor.lastrowid
        connection.close()

        return self.get_note(note_id)

    def get_all_notes(self, search=""):
        connection = connect_db()
        cursor = connection.cursor()

        if search:
            keyword = f"%{search}%"

            cursor.execute("""
                SELECT * FROM notes
                WHERE title LIKE ?
                   OR content LIKE ?
                   OR category LIKE ?
                ORDER BY is_pinned DESC, id DESC
            """, (keyword, keyword, keyword))

        else:
            cursor.execute("""
                SELECT * FROM notes
                ORDER BY is_pinned DESC, id DESC
            """)

        notes = [dict(row) for row in cursor.fetchall()]

        connection.close()
        return notes

    def get_note(self, note_id):
        connection = connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT * FROM notes WHERE id = ?
        """, (note_id,))

        note = cursor.fetchone()
        connection.close()

        return dict(note) if note else None

    def update_note(self, note_id, title, content, category):
        connection = connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE notes
            SET title = ?,
                content = ?,
                category = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (title, content, category, note_id))

        connection.commit()
        updated = cursor.rowcount > 0
        connection.close()

        return self.get_note(note_id) if updated else None

    def delete_note(self, note_id):
        connection = connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM notes WHERE id = ?
        """, (note_id,))

        connection.commit()
        deleted = cursor.rowcount > 0

        connection.close()
        return deleted

    def toggle_pin(self, note_id):
        connection = connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE notes
            SET is_pinned = CASE
                WHEN is_pinned = 1 THEN 0
                ELSE 1
            END,
            updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (note_id,))

        connection.commit()
        updated = cursor.rowcount > 0

        connection.close()
        return updated