import sys

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from codekingdom.core.quiz.enums import Difficulty
from codekingdom.db.session import get_engine
from codekingdom.oracle.constants import REPEAT_GAP
from codekingdom.services.content.constants import (
    LOW_SUPPLY,
    MAX_REPORTED_PLAYERS,
    SUPPLY_HEADER,
    SUPPLY_NOTE,
    SUPPLY_ROW,
)
from codekingdom.services.content.supply import measure_supply


def main() -> int:
    with Session(get_engine()) as db:
        supplies = measure_supply(db, db.execute(select(func.now())).scalar_one())
    sys.stdout.write(SUPPLY_HEADER)
    for supply in supplies:
        sys.stdout.write(
            SUPPLY_ROW.format(
                skill=supply.skill,
                easy=supply.questions[Difficulty.EASY],
                medium=supply.questions[Difficulty.MEDIUM],
                hard=supply.questions[Difficulty.HARD],
                players=supply.players,
                running_out=supply.running_out,
            )
        )
    sys.stdout.write(
        SUPPLY_NOTE.format(low=LOW_SUPPLY, days=REPEAT_GAP.days, players=MAX_REPORTED_PLAYERS)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
