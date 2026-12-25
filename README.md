# Library Management System

A web app for running a small library, built with Django. Librarians manage books and students and issue books. Students register, log in and see what they have borrowed.

![Home page](docs/home.png)

## Features

**Librarian (admin)**

- Add, search and delete books
- View and remove registered students
- Issue a book to a student for 14 days
- See every issued book, with a fine of Rs 5 per day once it is overdue
- Copy or export the issued books list to Excel, CSV or PDF

**Student**

- Register with a profile photo, then log in
- View and edit their profile, and change their password
- See their borrowed books, due dates and fines
- Search for books online through the Google Books API

| Books | Issued books |
| --- | --- |
| ![Book list](docs/books.png) | ![Issued books with fines](docs/issued.png) |

![Student profile](docs/profile.png)

## Built with

Python, Django 5.1, SQLite, Bootstrap and the Google Books API.

## Run it locally

You need Python 3.10 or newer.

```bash
git clone https://github.com/Toya01/Library-system.git
cd Library-system

python -m venv venv
venv\Scripts\activate        # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000.

- **Librarian:** choose **Admin Login** and use the superuser account you just created.
- **Student:** choose **Register**, fill in the form with a profile photo, then use **Student Login**.

To run the tests: `python manage.py test`

## Settings

The app runs without any of these. Set them as environment variables when you need them, and never commit their values.

| Variable | What it is for |
| --- | --- |
| `DJANGO_SECRET_KEY` | Django's secret key. Set your own for anything beyond local use. |
| `EMAIL_HOST_USER` | Gmail address for sending email |
| `EMAIL_HOST_PASSWORD` | Gmail app password for that address |

## Project structure

```
LibraryManagementSystem/   project settings and main URLs
library/                   the app: models, views, forms, templates
docs/                      screenshots used in this README
```

This is a learning project. It runs in debug mode and isn't set up for production.
