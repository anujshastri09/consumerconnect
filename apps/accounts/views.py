from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg
from .forms import RegisterForm, LoginForm, ProfileUpdateForm
from .models import User, Follow


def register_view(request):
    if request.user.is_authenticated:
        return redirect('listings:home')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to ConsumerConnect, {user.first_name}!')
            return redirect('listings:home')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('listings:home')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            next_url = request.GET.get('next', 'listings:home')
            messages.success(request, f'Welcome back, {user.get_full_name()}!')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid email or password.')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('accounts:login')


def profile_view(request, username):
    user = get_object_or_404(User, username=username)
    listings = user.listing_set.filter(is_active=True).order_by('-created_at')[:6]
    reviews = user.received_reviews.select_related('reviewer').order_by('-created_at')[:5]
    avg_rating = user.received_reviews.aggregate(avg=Avg('rating'))['avg'] or 0
    is_following = False
    if request.user.is_authenticated:
        is_following = Follow.objects.filter(follower=request.user, following=user).exists()
    context = {
        'profile_user': user,
        'listings': listings,
        'reviews': reviews,
        'avg_rating': round(avg_rating, 1),
        'is_following': is_following,
        'follower_count': user.followers.count(),
        'following_count': user.following.count(),
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def edit_profile_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile', username=request.user.username)
    else:
        form = ProfileUpdateForm(instance=request.user)
    return render(request, 'accounts/edit_profile.html', {'form': form})


@login_required
def toggle_follow_view(request, username):
    user_to_follow = get_object_or_404(User, username=username)
    if user_to_follow == request.user:
        messages.error(request, "You can't follow yourself.")
        return redirect('accounts:profile', username=username)
    follow, created = Follow.objects.get_or_create(follower=request.user, following=user_to_follow)
    if not created:
        follow.delete()
        messages.info(request, f'Unfollowed {user_to_follow.get_full_name()}')
    else:
        messages.success(request, f'Now following {user_to_follow.get_full_name()}')
    return redirect('accounts:profile', username=username)

