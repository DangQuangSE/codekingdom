from enum import StrEnum


class Building(StrEnum):
    TOWN_HALL = "town_hall"
    ACADEMY = "academy"
    TREASURY = "treasury"


class ChallengeStatus(StrEnum):
    OPEN = "open"
    PASSED = "passed"
    FAILED = "failed"
