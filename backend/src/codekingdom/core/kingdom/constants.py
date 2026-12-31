from datetime import timedelta

from codekingdom.core.kingdom.enums import Building

FIRST_LEVEL_COST = {Building.TOWN_HALL: 150, Building.ACADEMY: 80, Building.TREASURY: 100}
GOLD_RATE_PER_ACADEMY_LEVEL = 60
FIRST_TREASURY_CAPACITY = 200
HOUR = timedelta(hours=1)

CHALLENGE_QUESTIONS = 5
CHALLENGE_PASS = 4
