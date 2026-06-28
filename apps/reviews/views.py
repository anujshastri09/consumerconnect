from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg
from .models import Review
from apps.orders.models import Order
from apps.accounts.models import User


@login_required
def leave_review_view(request, order_pk):
    order = get_object_or_404(Order, pk=order_pk, buyer=request.user, status='completed')
    if hasattr(order, 'review'):
        messages.info(request, 'You already reviewed this order.')
        return redirect('orders:detail', pk=order_pk)
    if request.method == 'POST':
        rating = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '')
        review = Review.objects.create(
            order=order, reviewer=request.user, reviewee=order.seller,
            rating=rating, comment=comment
        )
        avg = order.seller.received_reviews.aggregate(avg=Avg('rating'))['avg'] or 5.0
        order.seller.reputation_score = round(avg, 1)
        order.seller.save(update_fields=['reputation_score'])
        messages.success(request, 'Review submitted!')
        return redirect('orders:detail', pk=order_pk)
    return render(request, 'reviews/leave_review.html', {'order': order})
