from dataclasses import dataclass
from datetime import datetime

from codekingdom.core.kingdom.buildings import gold_capacity
from codekingdom.core.kingdom.gold import deposit
from codekingdom.db.models import Kingdom
from codekingdom.services.kingdom.kingdoms import save_gold, settled_gold


@dataclass(frozen=True)
class Reward:
    gold_earned: int = 0
    gold_lost: int = 0
    knowledge_earned: int = 0


NO_REWARD = Reward()


def pay_reward(kingdom: Kingdom, gold: int, knowledge: int, now: datetime) -> Reward:
    kingdom.knowledge_points += knowledge
    before = settled_gold(kingdom, now)
    after = deposit(before, gold, gold_capacity(kingdom.treasury_level))
    save_gold(kingdom, after)
    earned = after.gold - before.gold
    return Reward(earned, gold - earned, knowledge)
