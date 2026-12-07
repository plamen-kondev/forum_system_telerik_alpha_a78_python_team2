from app.models.home import TopicPreview
from app.models.user import User
from app.repositories import profile_repository


def get_my_topics(user: User) -> list[TopicPreview]:
    return profile_repository.get_topics_by_author(user.id)


def get_participated_topics(user: User) -> list[TopicPreview]:
    return profile_repository.get_participated_topics(user.id)

