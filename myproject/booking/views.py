from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BookingForm, ProfileForm, UserRegistrationForm
from .models import Booking, Favorite, Review, Turf, UserProfile


SLOT_CHOICES = [
    '06:00 AM - 07:00 AM',
    '07:00 AM - 08:00 AM',
    '08:00 AM - 09:00 AM',
    '09:00 AM - 10:00 AM',
    '10:00 AM - 11:00 AM',
    '04:00 PM - 05:00 PM',
    '05:00 PM - 06:00 PM',
    '06:00 PM - 07:00 PM',
    '07:00 PM - 08:00 PM',
    '08:00 PM - 09:00 PM',
]


def home(request):
    featured_turfs = Turf.objects.filter(is_available=True)[:6]
    total_turfs = Turf.objects.count()
    total_bookings = Booking.objects.count()
    total_users = User.objects.count()
    latest_reviews = Review.objects.select_related('user', 'turf')[:4]

    context = {
        'featured_turfs': featured_turfs,
        'stats': {
            'turfs': total_turfs,
            'bookings': total_bookings,
            'users': total_users,
        },
        'latest_reviews': latest_reviews,
    }
    return render(request, 'booking/home.html', context)


def turf_list(request):
    turfs = Turf.objects.all()
    query = request.GET.get('q', '')
    location = request.GET.get('location', '')
    sport = request.GET.get('sport', '')
    price = request.GET.get('price', '')
    status = request.GET.get('status', '')

    if query:
        turfs = turfs.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if location:
        turfs = turfs.filter(location__icontains=location)
    if sport:
        turfs = turfs.filter(sports__icontains=sport)
    if price == 'low':
        turfs = turfs.order_by('price_per_hour')
    elif price == 'high':
        turfs = turfs.order_by('-price_per_hour')
    if status == 'available':
        turfs = turfs.filter(is_available=True)

    context = {
        'turfs': turfs,
        'filters': {
            'q': query,
            'location': location,
            'sport': sport,
            'price': price,
            'status': status,
        },
    }
    return render(request, 'booking/turf_list.html', context)


def turf_detail(request, slug):
    turf = get_object_or_404(Turf, slug=slug)
    selected_date = request.GET.get('date')
    if selected_date:
        try:
            selected_date = date.fromisoformat(selected_date)
        except ValueError:
            selected_date = date.today()
    else:
        selected_date = date.today()
    booked_slots = Booking.objects.filter(turf=turf, date=selected_date).values_list('slot_time', flat=True)
    available_slots = [slot for slot in SLOT_CHOICES if slot not in booked_slots]
    booking_form = BookingForm(available_slots=available_slots)
    favorite = False
    if request.user.is_authenticated:
        favorite = Favorite.objects.filter(user=request.user, turf=turf).exists()

    context = {
        'turf': turf,
        'available_slots': available_slots,
        'selected_date': selected_date,
        'booking_form': booking_form,
        'favorite': favorite,
    }
    return render(request, 'booking/turf_detail.html', context)


@login_required
def book_turf(request, turf_id):
    turf = get_object_or_404(Turf, id=turf_id)
    if request.method == 'POST':
        date_value = request.POST.get('date')
        try:
            selected_date = date.fromisoformat(date_value)
        except Exception:
            selected_date = date.today()
        booked_slots = Booking.objects.filter(turf=turf, date=selected_date).values_list('slot_time', flat=True)
        available_slots = [slot for slot in SLOT_CHOICES if slot not in booked_slots]
        booking_form = BookingForm(request.POST, available_slots=available_slots)
        if booking_form.is_valid():
            booking = booking_form.save(commit=False)
            booking.user = request.user
            booking.turf = turf
            booking.total_price = turf.price_per_hour
            booking.save()
            messages.success(request, 'Your turf booking is confirmed. Proceed to payment.')
            return redirect('payment', booking_id=booking.id)
        messages.error(request, 'Please choose a valid date and time slot.')
    else:
        booking_form = BookingForm(available_slots=SLOT_CHOICES)
        selected_date = date.today()

    context = {
        'turf': turf,
        'booking_form': booking_form,
        'selected_date': selected_date,
    }
    return render(request, 'booking/book.html', context)


@login_required
def payment(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    if request.method == 'POST':
        messages.success(request, 'Payment completed successfully. Your booking is secured.')
        return redirect('user_dashboard')
    return render(request, 'booking/payment.html', {'booking': booking})


@login_required
def user_dashboard(request):
    bookings = request.user.bookings.select_related('turf')
    favorites = request.user.favorites.select_related('turf')
    context = {
        'bookings': bookings,
        'favorites': favorites,
    }
    return render(request, 'booking/dashboard.html', context)


@login_required
def profile(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile was updated successfully.')
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile)

    recent_bookings = request.user.bookings.select_related('turf')[:5]
    context = {
        'form': form,
        'recent_bookings': recent_bookings,
    }
    return render(request, 'booking/profile.html', context)


@user_passes_test(lambda u: u.is_staff)
def admin_dashboard(request):
    total_turfs = Turf.objects.count()
    total_bookings = Booking.objects.count()
    total_users = User.objects.count()
    revenue = Booking.objects.filter(status='confirmed').aggregate(total=Sum('total_price'))['total'] or 0
    booking_stats = Booking.objects.values('status').annotate(count=Count('status'))
    context = {
        'total_turfs': total_turfs,
        'total_bookings': total_bookings,
        'total_users': total_users,
        'revenue': revenue,
        'booking_stats': booking_stats,
    }
    return render(request, 'booking/admin_dashboard.html', context)


@login_required
def favorites(request):
    turf_id = request.GET.get('turf')
    action = request.GET.get('action')
    if turf_id and action in ['add', 'remove']:
        turf = get_object_or_404(Turf, id=turf_id)
        if action == 'add':
            Favorite.objects.get_or_create(user=request.user, turf=turf)
            messages.success(request, f'{turf.name} was added to your wishlist.')
        else:
            Favorite.objects.filter(user=request.user, turf=turf).delete()
            messages.success(request, f'{turf.name} was removed from your wishlist.')
        return redirect('turf_detail', slug=turf.slug)

    favorites = request.user.favorites.select_related('turf')
    return render(request, 'booking/favorites.html', {'favorites': favorites})


def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome aboard! Your account is ready.')
            return redirect('home')
    else:
        form = UserRegistrationForm()
    return render(request, 'booking/register.html', {'form': form})


def about(request):
    return render(request, 'booking/about.html')


def contact(request):
    return render(request, 'booking/contact.html')
