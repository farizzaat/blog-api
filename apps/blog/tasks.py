from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from .models import Comment


@shared_task
def send_new_comment_email(comment_id: int) -> None:
    comment = (
        Comment.objects.select_related("post__author", "author")
        .filter(pk=comment_id)
        .first()
    )
    if not comment:
        return

    post = comment.post
    if post.author_id == comment.author_id:
        return

    commenter_name = f"{comment.author.first_name} {comment.author.last_name}".strip() or comment.author.email
    send_mail(
        subject=f'New comment on "{post.title}"',
        message=f"Author: {commenter_name}\n\nComment:\n{comment.body}",
        from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@blog.local"),
        recipient_list=[post.author.email],
        fail_silently=False,
    )