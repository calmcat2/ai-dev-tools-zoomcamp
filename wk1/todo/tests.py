from django.test import TestCase
from django.urls import reverse
from .models import Todo
from datetime import date

class TodoTests(TestCase):
    def setUp(self):
        self.todo = Todo.objects.create(title="Test Todo", description="Test Description", due_date=date.today())

    def test_todo_list_view(self):
        response = self.client.get(reverse("todo_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Todo")
        self.assertIn("unfinished_todos", response.context)
        self.assertIn("finished_todos", response.context)
        self.assertIn("calendar", response.context)

    def test_todo_create_view(self):
        response = self.client.post(reverse("todo_create"), {
            "title": "New Todo",
            "description": "New Description",
            "due_date": date.today(),
            "resolved": False
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Todo.objects.count(), 2)

    def test_todo_update_view(self):
        response = self.client.post(reverse("todo_update", args=[self.todo.pk]), {
            "title": "Updated Todo",
            "description": "Updated Description",
            "due_date": date.today(),
            "resolved": True
        })
        self.assertEqual(response.status_code, 302)
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.title, "Updated Todo")
        self.assertTrue(self.todo.resolved)

    def test_todo_delete_view(self):
        response = self.client.post(reverse("todo_delete", args=[self.todo.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Todo.objects.count(), 0)

    def test_todo_resolve_view(self):
        response = self.client.get(reverse("todo_resolve", args=[self.todo.pk]))
        self.assertEqual(response.status_code, 302)
        self.todo.refresh_from_db()
        self.assertTrue(self.todo.resolved)
