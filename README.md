# Turf Booking Web Application

A premium Django turf booking platform built with Bootstrap, modern glassmorphism styling, authentication, booking flow, admin analytics, and sample data.

## Setup

1. Create a virtual environment and activate it.

   powershell:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. Apply migrations.

   ```powershell
   cd myproject
   python manage.py migrate
   ```

3. Create a superuser.

   ```powershell
   python manage.py createsuperuser
   ```

4. Load sample turf data.

   ```powershell
   python manage.py loaddata sample_turfs.json
   ```

5. Run the development server.

   ```powershell
   python manage.py runserver
   ```

6. Open http://127.0.0.1:8000/

## Notes

- The default database is SQLite. To use MySQL, update `myproject/myproject/settings.py` with your MySQL credentials and install `mysqlclient`.
- Password reset uses the console email backend for development.
- Media files are stored in the `media/` directory.
