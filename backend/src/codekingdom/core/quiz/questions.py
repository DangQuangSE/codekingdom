def is_answer_correct(answer: str, correct_answer: str, has_options: bool) -> bool:
    if has_options:
        return answer == correct_answer
    return _visible_text(answer) == _visible_text(correct_answer)


def _visible_text(output: str) -> str:
    return "\n".join(line.rstrip() for line in output.splitlines()).rstrip("\n")
