from django.urls import path
from .views import (
    post_detail,
    like_post,
    like_comment,
    leaderboard
)

urlpatterns = [
    path("posts/<int:post_id>/", post_detail),
    path("posts/<int:post_id>/like/", like_post),
    path("comments/<int:comment_id>/like/", like_comment),
    path("leaderboard/", leaderboard),
]
