from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Order
from apps.listings.models import Listing


@login_required
def place_order_view(request, pk):
    listing = get_object_or_404(Listing, pk=pk, is_active=True)
    if listing.seller == request.user:
        messages.error(request, "You can't buy your own listing.")
        return redirect('listings:detail', pk=pk)
    if request.method == 'POST':
        note = request.POST.get('note', '')
        order = Order.objects.create(
            buyer=request.user,
            seller=listing.seller,
            listing=listing,
            total_price=listing.price,
            buyer_note=note,
        )
        messages.success(request, f'Order #{order.pk} placed! Seller will respond soon.')
        return redirect('orders:detail', pk=order.pk)
    return render(request, 'orders/place_order.html', {'listing': listing})


@login_required
def order_detail_view(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.user not in [order.buyer, order.seller]:
        messages.error(request, 'Access denied.')
        return redirect('listings:home')
    return render(request, 'orders/detail.html', {'order': order})


@login_required
def my_orders_view(request):
    purchases = Order.objects.filter(buyer=request.user).order_by('-created_at')
    sales = Order.objects.filter(seller=request.user).order_by('-created_at')
    return render(request, 'orders/my_orders.html', {'purchases': purchases, 'sales': sales})


@login_required
def update_order_status_view(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        valid_transitions = {
            'seller': {'pending': ['accepted', 'cancelled'], 'accepted': ['in_progress', 'cancelled'], 'in_progress': ['completed']},
            'buyer': {'pending': ['cancelled'], 'completed': ['returned']},
        }
        role = 'seller' if request.user == order.seller else 'buyer' if request.user == order.buyer else None
        if role and new_status in valid_transitions.get(role, {}).get(order.status, []):
            order.status = new_status
            if request.POST.get('note'):
                if role == 'seller':
                    order.seller_note = request.POST['note']
                else:
                    order.buyer_note = request.POST['note']
            order.save()
            messages.success(request, f'Order status updated to {new_status}.')
        else:
            messages.error(request, 'Invalid status update.')
    return redirect('orders:detail', pk=pk)

