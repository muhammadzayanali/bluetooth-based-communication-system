# 🔧 Installation Fix - psycopg2 Error

## Problem
The `psycopg2-binary` package requires PostgreSQL to be installed on your system, which causes installation errors on Windows.

## ✅ SOLUTION: Use Development Requirements

### Step 1: Use the Development Requirements File

```bash
# Instead of requirements.txt, use requirements-dev.txt
pip install -r requirements-dev.txt
```

This version:
- ✅ Uses SQLite (built into Python - no setup needed!)
- ✅ Removes PostgreSQL dependency
- ✅ Perfect for development
- ✅ All other features work the same

### Step 2: Update .env File

Make sure your `.env` file uses SQLite:

```env
# Comment out or remove PostgreSQL settings:
# DB_ENGINE=django.db.backends.postgresql
# DB_NAME=comtool_db
# DB_USER=postgres
# DB_PASSWORD=your_password
# DB_HOST=localhost
# DB_PORT=5432

# SQLite is used by default - no configuration needed!
```

### Step 3: Continue Setup

```bash
# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run server
python manage.py runserver
```

## 🎯 Alternative: Install PostgreSQL (Optional)

If you want to use PostgreSQL:

1. **Download PostgreSQL**: https://www.postgresql.org/download/windows/
2. **Install it** (remember the password!)
3. **Add to PATH**: `C:\Program Files\PostgreSQL\15\bin`
4. **Then install**: `pip install -r requirements.txt`

But for development, **SQLite is recommended!** It's:
- ✅ Easier to setup
- ✅ No configuration needed
- ✅ Perfect for development
- ✅ Can migrate to PostgreSQL later for production

## 📝 Current Status

Your virtual environment is created and activated. Just run:

```bash
pip install -r requirements-dev.txt
```

Then continue with migrations and running the server!

## 🚀 Quick Commands

```bash
# 1. Install dependencies (use dev version)
pip install -r requirements-dev.txt

# 2. Copy environment file
copy env.example .env

# 3. Run migrations
python manage.py makemigrations
python manage.py migrate

# 4. Create remaining app files
# Follow COMPLETE_BACKEND_FILES.md to create auth, chats, feedback apps

# 5. Run migrations again
python manage.py makemigrations
python manage.py migrate

# 6. Create superuser
python manage.py createsuperuser

# 7. Run server
python manage.py runserver
```

## ✅ What's Different?

**requirements.txt** (Production)
- Uses PostgreSQL
- Requires PostgreSQL installed
- Better for production

**requirements-dev.txt** (Development) ← Use this!
- Uses SQLite (built-in)
- No extra installation needed
- Perfect for development

Everything else works the same! 🎉

