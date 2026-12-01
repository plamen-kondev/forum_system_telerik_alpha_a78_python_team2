from fastapi import APIRouter, Depends
from app.models.topic import Topic, TopicCreate
from app.services import topic_service
from app.common.auth import require_not_blocked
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