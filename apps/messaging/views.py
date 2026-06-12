from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .models import Conversation, Message

User = get_user_model()


@login_required
def inbox(request):
    conversations = (
        Conversation.objects.filter(participants=request.user)
        .prefetch_related("participants", "messages")
        .distinct()
    )
    return render(request, "messaging/inbox.html", {"conversations": conversations})


@login_required
def conversation_view(request, pk):
    convo = get_object_or_404(
        Conversation.objects.prefetch_related("participants"),
        pk=pk,
        participants=request.user,
    )
    if request.method == "POST":
        body = request.POST.get("body", "").strip()
        if body:
            Message.objects.create(conversation=convo, sender=request.user, body=body)
            convo.save(update_fields=["updated_at"])
            return redirect("messaging:conversation", pk=convo.pk)
    # mark messages from others as read
    convo.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)
    msgs = convo.messages.select_related("sender")
    return render(
        request,
        "messaging/conversation.html",
        {"conversation": convo, "messages": msgs, "other": convo.other_participant(request.user)},
    )


@login_required
def start_conversation(request, user_id):
    other = get_object_or_404(User, pk=user_id)
    if other == request.user:
        return redirect("messaging:inbox")
    # find an existing 1-1 conversation
    existing = (
        Conversation.objects.filter(participants=request.user)
        .filter(participants=other)
        .first()
    )
    if existing:
        return redirect("messaging:conversation", pk=existing.pk)
    convo = Conversation.objects.create(subject=f"With {other.get_full_name() or other.username}")
    convo.participants.add(request.user, other)
    return redirect("messaging:conversation", pk=convo.pk)
