from codekingdom.core.skills.enums import Skill, Topic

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
UNLOCK_COST = 10
