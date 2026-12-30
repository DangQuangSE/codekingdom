from enum import StrEnum


class QuestionKind(StrEnum):
    KNOWLEDGE = "knowledge"
    OUTPUT = "output"


class Difficulty(StrEnum):
    EASY = "EASY"
    MEDIUM = "MEDIUM"
    HARD = "HARD"


class AttemptContext(StrEnum):
    LEARN = "learn"
    REVIEW = "review"
    CHALLENGE = "challenge"
    BOSS = "boss"


class ReviewStatus(StrEnum):
    OPENED = "opened"
    ADVANCED = "advanced"
    RESTARTED = "restarted"
    PATCHED = "patched"
