# Database Schema

This Django project uses the following core models:

- `Turf`
  - `name`, `slug`, `location`, `sports`, `description`
  - `price_per_hour`, `rating`, `review_count`, `is_available`
  - `cover_image` and `gallery_images` for dynamic presentation
  - relations: `bookings`, `reviews`, `favorites`

- `UserProfile`
  - One-to-one relation with Django `User`
  - `phone`, `location`, `profile_image`
  - automatically created via signals when a user registers

- `Booking`
  - ForeignKey to `User`
  - ForeignKey to `Turf`
  - `date`, `slot_time`, `total_price`, `status`, `created_at`
  - unique booking constraint on `(turf, date, slot_time)` to prevent double booking

- `Review`
  - ForeignKey to `User`
  - ForeignKey to `Turf`
  - `rating`, `comment`, `created_at`

- `Favorite`
  - ForeignKey to `User`
  - ForeignKey to `Turf`
  - unique constraint on `(user, turf)`

Additional notes:
- The default database is SQLite, with optional MySQL support via `mysqlclient`.
- Media uploads are stored in `media/` and static assets are served from app-level static directories in development.
