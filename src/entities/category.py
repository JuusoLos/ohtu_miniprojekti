from dataclasses import dataclass, field

@dataclass
class Category:
    id: int
    name: str
    citations: list = field(default_factory=list)
