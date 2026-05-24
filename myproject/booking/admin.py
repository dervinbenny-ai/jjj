from django.contrib import admin
from .models import Turf, Booking, Review, Favorite, UserProfile


@admin.register(Turf)
class TurfAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'price_per_hour', 'rating', 'is_available')
    search_fields = ('name', 'location', 'sports')
    list_filter = ('is_available',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'turf', 'user', 'date', 'slot_time', 'status', 'total_price')
    list_filter = ('status', 'date')
    search_fields = ('turf__name', 'user__username', 'slot_time')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('turf', 'user', 'rating', 'created_at')
    list_filter = ('rating',)


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'turf', 'created_at')


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'location')
