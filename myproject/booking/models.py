from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class UserProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20, blank=True)
    location = models.CharField(max_length=120, blank=True)
    profile_image = models.ImageField(upload_to='profiles/', blank=True, null=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Turf(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    location = models.CharField(max_length=180)
    sports = models.CharField(max_length=180, default='Football, Cricket')
    description = models.TextField(blank=True)
    price_per_hour = models.DecimalField(max_digits=7, decimal_places=2)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=4.8)
    review_count = models.PositiveIntegerField(default=24)
    is_available = models.BooleanField(default=True)
    cover_image = models.URLField(blank=True)
    gallery_images = models.TextField(blank=True, help_text='Comma-separated image URLs')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('turf_detail', args=[self.slug])

    def sport_list(self):
        return [sport.strip() for sport in self.sports.split(',') if sport.strip()]

    def gallery_list(self):
        return [url.strip() for url in self.gallery_images.split(',') if url.strip()]

    def availability_text(self):
        return 'Available' if self.is_available else 'Fully booked'


class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    turf = models.ForeignKey(Turf, on_delete=models.CASCADE, related_name='bookings')
    date = models.DateField()
    slot_time = models.CharField(max_length=50)
    total_price = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('turf', 'date', 'slot_time')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} - {self.turf.name} @ {self.slot_time} on {self.date}'

    def invoice_number(self):
        return f'INV-{self.id:06d}'


class Review(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    turf = models.ForeignKey(Turf, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(default=5)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.turf.name} review by {self.user.username}'


class Favorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favorites')
    turf = models.ForeignKey(Turf, on_delete=models.CASCADE, related_name='favorites')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'turf')

    def __str__(self):
        return f'{self.user.username} favorites {self.turf.name}'
