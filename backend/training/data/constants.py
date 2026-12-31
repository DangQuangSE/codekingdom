from pathlib import Path

DATA_FILE = Path("data/assistments_2009_2010.csv")
ENCODING = "latin-1"

ORDER = "order_id"
LEARNER = "user_id"
QUESTION = "problem_id"
IS_MAIN_PROBLEM = "original"
IS_CORRECT = "correct"
ANSWER_TYPE = "answer_type"
SKILL = "skill_id"
COLUMNS = (ORDER, LEARNER, QUESTION, IS_MAIN_PROBLEM, IS_CORRECT, ANSWER_TYPE, SKILL)

TRUE = "1"
OUTCOMES = {"0": False, "1": True}
SINGLE_CHOICE = "choose_1"
EMPTY_SKILLS = ("", "NA")

TEST_SHARE = 0.2
SPLIT_SEED = 2026

MISSING_COLUMNS = "file thiếu cột: {names}"
