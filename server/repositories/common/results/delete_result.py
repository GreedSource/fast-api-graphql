from dataclasses import dataclass


@dataclass
class DeleteResult:
    deleted_count: int
