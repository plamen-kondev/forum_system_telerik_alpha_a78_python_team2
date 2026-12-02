from fastapi import APIRouter, Depends, Path
from app.models.topic import Topic, TopicCreate
from app.services import topic_service
from app.common.auth import require_not_blocked, get_optional_user
from app.models.user import User

router = APIRouter(prefix='/api/topics', tags=['Topics'])

@router.post(
    '',
    response_model=Topic,
    status_code=201,
    summary='Create a topic',
    description='Creates a new topic'
    )
def create(data: TopicCreate, user : User = Depends(require_not_blocked)):
    
    return topic_service.create_topic(data, user.id)


@router.get(
    '/{topic_id}',
    response_model=Topic,
    status_code=200,
    summary='Get a topic',
    description='Get a topic by its unique topic id'
)
def get_topic_by_id(topic_id : int = Path(gt=0), user: User | None = Depends(get_optional_user)) -> Topic:
    return topic_service.get_topic_by_id(topic_id, user)