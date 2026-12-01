import json
from pathlib import Path

from note import Note


class JsonNoteRepository:
    def __init__(self, file_path):
        self.file_path = Path(file_path)

    def get_all(self):
        if not self.file_path.exists():
            return []

        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, list):
                raise ValueError("Некорректная структура файла заметок.")

            return [Note.from_dict(item) for item in data]

        except json.JSONDecodeError as error:
            raise ValueError(
                f"Ошибка чтения файла заметок: {error}"
            ) from error

        except (KeyError, TypeError) as error:
            raise ValueError(
                "Файл заметок содержит некорректные данные."
            ) from error

    def save_all(self, notes):
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(
                [note.to_dict() for note in notes],
                file,
                ensure_ascii=False,
                indent=4
            )