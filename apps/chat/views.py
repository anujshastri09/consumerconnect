from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Conversation, Message
from apps.accounts.models import User


@login_required
def inbox_view(request):
    conversations = request.user.conversations.prefetch_related('participants', 'messages').order_by('-updated_at')
    return render(request, 'chat/inbox.html', {'conversations': conversations})


@login_required
def conversation_view(request, pk):
    conversation = get_object_or_404(Conversation, pk=pk)
    if request.user not in conversation.participants.all():
        messages.error(request, 'Access denied.')
        return redirect('chat:inbox')
    conversation.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Message.objects.create(conversation=conversation, sender=request.user, content=content)
            conversation.save()  # Update timestamp
            return redirect('chat:conversation', pk=pk)
    all_messages = conversation.messages.select_related('sender').all()
    return render(request, 'chat/conversation.html', {'conversation': conversation, 'chat_messages': all_messages})


@login_required
def start_conversation_view(request, username):
    other_user = get_object_or_404(User, username=username)
    if other_user == request.user:
        messages.error(request, "You can't message yourself.")
        return redirect('listings:home')
    existing = Conversation.objects.filter(participants=request.user).filter(participants=other_user).first()
    if existing:
        return redirect('chat:conversation', pk=existing.pk)
    conversation = Conversation.objects.create()
    conversation.participants.add(request.user, other_user)
    return redirect('chat:conversation', pk=conversation.pk)
