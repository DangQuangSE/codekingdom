from fastapi import APIRouter

from codekingdom.api.deps import CurrentUserId, DbSession, Now
from codekingdom.api.schemas.common import ErrorOut
from codekingdom.api.schemas.skills import SkillMapOut
from codekingdom.core.skills.skills import Skill
from codekingdom.services.skills import skills

router = APIRouter(tags=["skills"], responses={401: {"model": ErrorOut}})


@router.get("/skills", response_model=SkillMapOut)
def get_skills(db: DbSession, user_id: CurrentUserId) -> skills.SkillMapView:
    return skills.view_skills(db, user_id)


@router.post(
    "/skills/{name}/unlock", response_model=SkillMapOut, responses={409: {"model": ErrorOut}}
)
def unlock_skill(
    name: Skill, db: DbSession, now: Now, user_id: CurrentUserId
) -> skills.SkillMapView:
    return skills.unlock_skill(db, user_id, name, now)
