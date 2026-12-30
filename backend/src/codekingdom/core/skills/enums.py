from enum import StrEnum


class Topic(StrEnum):
    PYTHON = "python"
    SQL = "sql"


class Skill(StrEnum):
    PYTHON_TYPES = "python_types"
    PYTHON_FUNCTIONS = "python_functions"
    PYTHON_CLASSES = "python_classes"
    PYTHON_ITERATORS = "python_iterators"
    SQL_JOIN = "sql_join"
    SQL_GROUP_BY = "sql_group_by"
    SQL_NULL = "sql_null"
    SQL_WINDOW = "sql_window"
