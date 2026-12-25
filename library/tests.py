from datetime import date, timedelta

from django.contrib.auth.models import User
from django.test import TestCase

from .models import Book, IssuedBook, Student


class LibraryTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('librarian', password='test-only')
        self.user = User.objects.create_user('asha', first_name='Asha', last_name='Example', password='test-only')
        self.student = Student.objects.create(user=self.user, branch='IT', classroom='L5')
        self.book = Book.objects.create(name="The Reader's Guide", author='A. Writer', isbn=1001, category='Fiction')
        self.other = Book.objects.create(name='Walden', author='H. D. Thoreau', isbn=1002, category='Essays')

    def issue(self, book, days_ago=0):
        issue = IssuedBook.objects.create(student_id=self.user.id, isbn=book.isbn)
        issued = date.today() - timedelta(days=days_ago)
        # update() because issued_date is set automatically on save
        IssuedBook.objects.filter(id=issue.id).update(issued_date=issued, expiry_date=issued + timedelta(days=14))
        return issue

    def delete_urls(self):
        return [f'/delete_book/{self.book.id}/', f'/delete_student/{self.student.id}/', f'/delete_issue/{self.issue(self.book).id}/']

    def assertNothingDeleted(self):
        self.assertEqual((Book.objects.count(), Student.objects.count(), IssuedBook.objects.count()), (2, 1, 1))

    def test_visitors_and_students_cannot_delete(self):
        urls = self.delete_urls()
        for login in (False, True):
            if login:
                self.client.force_login(self.user)
            for url in urls:
                self.assertIn('/admin_login', self.client.post(url).url)
        self.assertNothingDeleted()

    def test_opening_a_delete_link_deletes_nothing(self):
        urls = self.delete_urls()
        self.client.force_login(self.admin)
        for url in urls:
            self.assertEqual(self.client.get(url).status_code, 405)
        self.assertNothingDeleted()

    def test_admin_can_delete(self):
        urls = self.delete_urls()
        self.client.force_login(self.admin)
        for url in urls:
            self.assertEqual(self.client.post(url).status_code, 302)
        self.assertEqual((Book.objects.count(), Student.objects.count(), IssuedBook.objects.count()), (1, 0, 0))

    def test_admin_pages_are_for_admins_only(self):
        self.issue(self.book)
        pages = ['/add_book/', '/view_books/', '/view_students/', '/issue_book/', '/view_issued_book/']
        self.client.force_login(self.user)
        for page in pages:
            self.assertIn('/admin_login', self.client.get(page).url)
        self.client.force_login(self.admin)
        for page in pages:
            self.assertEqual(self.client.get(page).status_code, 200)

    def test_profile_works_without_a_photo(self):
        self.client.force_login(self.user)
        self.assertContains(self.client.get('/profile/'), 'students.png')

    def test_issued_books_page_links_to_a_working_delete(self):
        issue = self.issue(self.book)
        self.client.force_login(self.admin)
        self.assertContains(self.client.get('/view_issued_book/'), f'action="/delete_issue/{issue.id}/"')

    def test_student_sees_each_book_with_its_own_dates_and_fine(self):
        self.issue(self.book)
        self.issue(self.other, days_ago=20)
        self.client.force_login(self.user)
        response = self.client.get('/student_issued_books/')
        rows = [(r['book'].name, r['issue'].issued_date, r['fine']) for r in response.context['issued_books']]
        self.assertEqual(rows, [
            (self.book.name, date.today(), 0),
            ('Walden', date.today() - timedelta(days=20), 30),
        ])
        self.assertContains(response, '<tr class="text-center">', count=3)  # the heading and one row per book
