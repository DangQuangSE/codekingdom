from enum import StrEnum


class RunStatus(StrEnum):
    OK = "ok"
    FAILED = "failed"
    KILLED = "killed"
    TOO_LONG = "too_long"
    UNSTABLE = "unstable"
    UNORDERED = "unordered"
