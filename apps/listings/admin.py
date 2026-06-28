from django.contrib import admin
from .models import Category, Listing, ListingImage, Wishlist

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'seller', 'listing_type', 'price', 'is_active', 'created_at')
    list_filter = ('listing_type', 'is_active', 'category')
    search_fields = ('title', 'seller__email')
    list_editable = ('is_active',)

admin.site.register(ListingImage)
admin.site.register(Wishlist)



