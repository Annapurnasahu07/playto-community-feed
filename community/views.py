

# Create your views here.

from django.shortcuts import get_object_or_404
from django.db import transaction, IntegrityError
from django.utils.timezone import now
from datetime import timedelta
from django.db.models import Sum

from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Post, Comment, Like, KarmaTransaction

def build_comment_tree(comments):
    mp = {}
    tree = []

    for c in comments:
        mp[c.id] = {
            "id": c.id,
            "content": c.content,
            "author": c.author.username,
            "children": []
        }

    for c in comments:
        if c.parent_id:
            mp[c.parent_id]["children"].append(mp[c.id])
        else:
            tree.append(mp[c.id])

    return tree


@api_view(["GET"])
def post_detail(request, post_id):
    post = Post.objects.select_related("author").get(id=post_id)

    comments = (
        Comment.objects
        .filter(post=post)
        .select_related("author")
        .order_by("created_at")
    )

    return Response({
        "post": {
            "id": post.id,
            "author": post.author.username,
            "content": post.content,
        },
        "comments": build_comment_tree(comments)
    })

@api_view(["POST"])
def like_post(request, post_id):
    user = request.user
    post = get_object_or_404(Post, id=post_id)

    try:
        with transaction.atomic():
            Like.objects.create(user=user, post=post)
            KarmaTransaction.objects.create(
                user=post.author,
                points=5
            )
    except IntegrityError:
        pass  # already liked

    return Response({"message": "Post liked"})


@api_view(["POST"])
def like_comment(request, comment_id):
    user = request.user
    comment = get_object_or_404(Comment, id=comment_id)

    try:
        with transaction.atomic():
            Like.objects.create(user=user, comment=comment)
            KarmaTransaction.objects.create(
                user=comment.author,
                points=1
            )
    except IntegrityError:
        pass

    return Response({"message": "Comment liked"})

@api_view(["GET"])
def leaderboard(request):
    last_24h = now() - timedelta(hours=24)

    data = (
        KarmaTransaction.objects
        .filter(created_at__gte=last_24h)
        .values("user__username")
        .annotate(total_karma=Sum("points"))
        .order_by("-total_karma")[:5]
    )

    return Response(data)
