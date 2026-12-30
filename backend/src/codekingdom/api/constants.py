from codekingdom.services.accounts.constants import (
    INVALID_PASSWORD,
    INVALID_USERNAME,
    LOGIN_BLOCKED,
    WRONG_CREDENTIALS,
)
from codekingdom.services.battle.constants import BATTLE_NOT_FOUND
from codekingdom.services.errors import ErrorMessage
from codekingdom.services.quiz.constants import ATTEMPT_NOT_FOUND

API_PREFIX = "/api"
SESSION_COOKIE = "ck_session"

MAX_CREDENTIAL_INPUT = 200
MAX_ANSWER_LENGTH = 2000
MIN_REPORT_LENGTH = 5
MAX_REPORT_LENGTH = 1000

NOT_SIGNED_IN = ErrorMessage("NOT_SIGNED_IN", "Hãy bắt đầu chơi hoặc đăng nhập.")

DEFAULT_ERROR_STATUS = 409
STATUS_BY_CODE = {
    INVALID_USERNAME.code: 400,
    INVALID_PASSWORD.code: 400,
    WRONG_CREDENTIALS.code: 403,
    LOGIN_BLOCKED.code: 429,
    ATTEMPT_NOT_FOUND.code: 404,
    BATTLE_NOT_FOUND.code: 404,
}
