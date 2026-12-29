class GameError(Exception):
    """Người chơi làm một việc mà luật game không cho phép."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
