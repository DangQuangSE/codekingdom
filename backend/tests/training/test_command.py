import csv

from training.data.constants import COLUMNS, DATA_FILE
from training.evaluation.command import main


def test_missing_data_is_explained(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert main() == 1
    assert DATA_FILE.name in capsys.readouterr().err


def test_every_model_gets_a_row(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    DATA_FILE.parent.mkdir()
    with DATA_FILE.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(COLUMNS)
        for order in range(400):
            learner, question = order % 20, order % 7
            is_correct = int((learner + question + order // 20) % 3 > 0)
            writer.writerow([order, learner, question, 1, is_correct, "algebra", question % 2])
    assert main() == 0
    rows = [line for line in capsys.readouterr().out.splitlines() if line.startswith("|")]
    assert len(rows) == 6
