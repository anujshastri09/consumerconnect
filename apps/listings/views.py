from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Listing, ListingImage, Category, Wishlist
from .forms import ListingForm, SearchForm


def home_view(request):
    listings = Listing.objects.filter(is_active=True).select_related('seller', 'category')
    categories = Category.objects.all()
    form = SearchForm(request.GET)

    if form.is_valid():
        q = form.cleaned_data.get('q')
        category = form.cleaned_data.get('category')
        listing_type = form.cleaned_data.get('listing_type')
        min_price = form.cleaned_data.get('min_price')
        max_price = form.cleaned_data.get('max_price')
        city = form.cleaned_data.get('city')

        if q:
            listings = listings.filter(Q(title__icontains=q) | Q(description__icontains=q))
        if category:
            listings = listings.filter(category=category)
        if listing_type:
            listings = listings.filter(listing_type=listing_type)
        if min_price:
            listings = listings.filter(price__gte=min_price)
        if max_price:
            listings = listings.filter(price__lte=max_price)
        if city:
            listings = listings.filter(city__icontains=city)

    # Pagination
    from django.core.paginator import Paginator
    paginator = Paginator(listings, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'listings': page_obj,
        'categories': categories,
        'form': form,
        'total_count': listings.count(),
    }
    return render(request, 'listings/home.html', context)


def listing_detail_view(request, pk):
    listing = get_object_or_404(Listing, pk=pk, is_active=True)
    listing.views_count += 1
    listing.save(update_fields=['views_count'])

    related = Listing.objects.filter(
        category=listing.category, is_active=True
    ).exclude(pk=pk)[:4]

    is_wishlisted = False
    if request.user.is_authenticated:
        is_wishlisted = Wishlist.objects.filter(user=request.user, listing=listing).exists()

    context = {
        'listing': listing,
        'related': related,
        'is_wishlisted': is_wishlisted,
    }
    return render(request, 'listings/detail.html', context)


@login_required
def create_listing_view(request):
    if request.method == 'POST':
        form = ListingForm(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.seller = request.user
            listing.save()
            images = request.FILES.getlist('images')
            for i, img in enumerate(images[:5]):  # max 5 images
                ListingImage.objects.create(listing=listing, image=img, is_primary=(i == 0))
            messages.success(request, 'Listing created successfully!')
            return redirect('listings:detail', pk=listing.pk)
    else:
        form = ListingForm()
    return render(request, 'listings/create.html', {'form': form})


@login_required
def edit_listing_view(request, pk):
    listing = get_object_or_404(Listing, pk=pk, seller=request.user)
    if request.method == 'POST':
        form = ListingForm(request.POST, request.FILES, instance=listing)
        if form.is_valid():
            form.save()
            messages.success(request, 'Listing updated!')
            return redirect('listings:detail', pk=listing.pk)
    else:
        form = ListingForm(instance=listing)
    return render(request, 'listings/edit.html', {'form': form, 'listing': listing})


@login_required
def delete_listing_view(request, pk):
    listing = get_object_or_404(Listing, pk=pk, seller=request.user)
    if request.method == 'POST':
        listing.is_active = False
        listing.save()
        messages.success(request, 'Listing removed.')
        return redirect('accounts:profile', username=request.user.username)
    return render(request, 'listings/confirm_delete.html', {'listing': listing})


@login_required
def toggle_wishlist_view(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    wishlist, created = Wishlist.objects.get_or_create(user=request.user, listing=listing)
    if not created:
        wishlist.delete()
        messages.info(request, 'Removed from wishlist.')
    else:
        messages.success(request, 'Added to wishlist!')
    return redirect('listings:detail', pk=pk)


@login_required
def wishlist_view(request):
    wishlisted = Wishlist.objects.filter(user=request.user).select_related('listing').order_by('-added_at')
    return render(request, 'listings/wishlist.html', {'wishlisted': wishlisted})


def my_listings_view(request):
    if not request.user.is_authenticated:
        return redirect('accounts:login')
    listings = Listing.objects.filter(seller=request.user).order_by('-created_at')
    return render(request, 'listings/my_listings.html', {'listings': listings})

