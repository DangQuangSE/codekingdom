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


TOPIC_OF = {
    Skill.PYTHON_TYPES: Topic.PYTHON,
    Skill.PYTHON_FUNCTIONS: Topic.PYTHON,
    Skill.PYTHON_CLASSES: Topic.PYTHON,
    Skill.PYTHON_ITERATORS: Topic.PYTHON,
    Skill.SQL_JOIN: Topic.SQL,
    Skill.SQL_GROUP_BY: Topic.SQL,
    Skill.SQL_NULL: Topic.SQL,
    Skill.SQL_WINDOW: Topic.SQL,
}

STARTER_SKILLS = (Skill.PYTHON_TYPES, Skill.SQL_JOIN)
# Giá trị khởi điểm: khoảng 5 câu đúng mức vừa cho mỗi kỹ năng mới.
UNLOCK_COST = 10
