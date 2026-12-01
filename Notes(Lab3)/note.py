from dataclasses import dataclass
from datetime import datetime


@dataclass
class Note:
    id: int
    title: str
    content: str
    created_at: str
    updated_at: str

    @classmethod
    def create(cls, note_id, title, content):
        now = datetime.now().isoformat(timespec="seconds")
        return cls(
            id=note_id,
            title=title,
            content=content,
            created_at=now,
            updated_at=now
        )

    def update(self, title, content):
        self.title = title
        self.content = content
        self.updated_at = datetime.now().isoformat(timespec="seconds")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data["id"],
            title=data["title"],
            content=data["content"],
            created_at=data["created_at"],
            updated_at=data["updated_at"]
        )