import sqlite3


class DatabaseRepository:
    def __init__(self, path):
        self.connection = sqlite3.connect(path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL CHECK (length(name) <= 256),
                message TEXT NOT NULL CHECK (length(message) <= 8096)
            )
        """)

    def get_by_id(self, comment_id: int):
        row = self.connection.execute(
            "SELECT id, name, message FROM comments WHERE id = ?", (comment_id,)
        ).fetchone()
        if row is None:
            return None
        return dict(row)

    def get_by_name(self, username: str):
        rows = self.connection.execute(
            "SELECT id, name, message FROM comments WHERE name = ?",
            (username,),
        ).fetchall()
        return [dict(row) for row in rows]

    def add(self, comment_id: int, username: str, message: str):
        if type(comment_id) is not int:
            raise TypeError("ID должен быть целым числом")
        if not isinstance(username, str):
            raise TypeError("Имя должно быть строкой")
        if len(username) > 256:
            raise ValueError("Имя должно содержать не больше 256 символов")
        self._validate_message(message)
        self.connection.execute(
            "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
            (comment_id, username, message),
        )
        self.connection.commit()
        return True

    def update(self, comment_id: int, new_message: str):
        self._validate_message(new_message)
        self.connection.execute(
            "UPDATE comments SET message = ? WHERE id = ?", (new_message, comment_id)
        )
        self.connection.commit()

    def delete(self, comment_id: int):
        self.connection.execute("DELETE FROM comments WHERE id = ?", (comment_id,))
        self.connection.commit()

    def close(self):
        self.connection.close()

    @staticmethod
    def _validate_message(message):
        if not isinstance(message, str):
            raise TypeError("Сообщение должно быть строкой")
        if len(message) > 8096:
            raise ValueError("Сообщение должно содержать не больше 8096 символов")
