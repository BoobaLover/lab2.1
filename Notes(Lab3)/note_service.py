from note import Note


class NoteService:
    def __init__(self, repository):
        self.repository = repository

    def get_all_notes(self):
        return self.repository.get_all()

    def get_note_by_id(self, note_id):
        notes = self.repository.get_all()

        for note in notes:
            if note.id == note_id:
                return note

        return None

    def create_note(self, title, content):
        title = title.strip()

        if not title:
            raise ValueError("Введите заголовок заметки.")

        notes = self.repository.get_all()
        next_id = max((note.id for note in notes), default=0) + 1

        note = Note.create(next_id, title, content)
        notes.append(note)
        self.repository.save_all(notes)

        return note

    def update_note(self, note_id, title, content):
        title = title.strip()

        if not title:
            raise ValueError("Введите заголовок заметки.")

        notes = self.repository.get_all()

        for note in notes:
            if note.id == note_id:
                note.update(title, content)
                self.repository.save_all(notes)
                return note

        raise ValueError("Заметка не найдена.")

    def delete_note(self, note_id):
        notes = self.repository.get_all()
        updated_notes = [
            note for note in notes
            if note.id != note_id
        ]

        if len(notes) == len(updated_notes):
            return False

        self.repository.save_all(updated_notes)
        return True

    def search_notes(self, query):
        query = query.strip().lower()
        notes = self.repository.get_all()

        if not query:
            return notes

        return [
            note for note in notes
            if query in note.title.lower()
            or query in note.content.lower()
        ]