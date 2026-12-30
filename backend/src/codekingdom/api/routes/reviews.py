from fastapi import APIRouter

from codekingdom.api.deps import CurrentUserId, DbSession, Now
from codekingdom.api.schemas.common import ErrorOut
from codekingdom.api.schemas.reviews import NotebookOut
from codekingdom.services.quiz import reviews

router = APIRouter(tags=["reviews"], responses={401: {"model": ErrorOut}})


@router.get("/reviews", response_model=NotebookOut)
def get_reviews(db: DbSession, now: Now, user_id: CurrentUserId) -> reviews.NotebookView:
    """Sổ Sửa Bug: các câu chưa vá, câu đến hạn đứng trước."""
    return reviews.view_notebook(db, user_id, now)
