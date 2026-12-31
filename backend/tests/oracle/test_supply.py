from codekingdom.oracle.supply import count_suitable


def test_only_questions_near_the_target_are_suitable():
    typed = 0.0
    # Hiệu 147 điểm Elo ứng với xác suất đúng khoảng 0,7.
    assert count_suitable(1200, [(1053, typed), (700, typed), (1500, typed)]) == 1


def test_guessing_makes_a_question_easier():
    assert count_suitable(1200, [(1200, 0.0)]) == 0
    assert count_suitable(1200, [(1200, 0.25)]) == 1
