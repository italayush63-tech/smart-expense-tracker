from decimal import Decimal

from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from .models import Budget, Category, Expense


class ExpenseTrackerTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("ayush", password="Test@12345")
        self.other = User.objects.create_user("other", password="Test@12345")
        self.food = Category.objects.create(user=self.user, name="Food")
        self.client.force_authenticate(user=self.user)

    def test_register_and_login(self):
        self.client.force_authenticate(user=None)
        r = self.client.post(
            "/api/register/",
            {"username": "newuser", "email": "n@x.com", "password": "Test@12345"},
            format="json",
        )
        self.assertEqual(r.status_code, 201)
        r = self.client.post(
            "/api/token/",
            {"username": "newuser", "password": "Test@12345"},
            format="json",
        )
        self.assertEqual(r.status_code, 200)
        self.assertIn("access", r.data)

    def test_expenses_require_login(self):
        self.client.force_authenticate(user=None)
        r = self.client.get("/api/expenses/")
        self.assertEqual(r.status_code, 401)

    def test_create_expense(self):
        r = self.client.post(
            "/api/expenses/",
            {"title": "Lunch", "amount": "120.50", "date": "2026-11-19",
             "category": self.food.id},
            format="json",
        )
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Expense.objects.filter(user=self.user).count(), 1)

    def test_negative_amount_rejected(self):
        r = self.client.post(
            "/api/expenses/",
            {"title": "Bad", "amount": "-5", "date": "2026-11-19",
             "category": self.food.id},
            format="json",
        )
        self.assertEqual(r.status_code, 400)

    def test_user_cannot_see_other_users_expenses(self):
        other_cat = Category.objects.create(user=self.other, name="Secret")
        Expense.objects.create(
            user=self.other, category=other_cat, title="Private",
            amount=Decimal("99"), date="2026-11-19",
        )
        r = self.client.get("/api/expenses/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["count"], 0)

    def test_cannot_use_other_users_category(self):
        other_cat = Category.objects.create(user=self.other, name="Secret")
        r = self.client.post(
            "/api/expenses/",
            {"title": "Hack", "amount": "10", "date": "2026-11-19",
             "category": other_cat.id},
            format="json",
        )
        self.assertEqual(r.status_code, 400)

    def test_summary_and_budget_alert(self):
        Expense.objects.create(user=self.user, category=self.food, title="A",
                               amount=Decimal("100"), date="2026-11-10")
        Expense.objects.create(user=self.user, category=self.food, title="B",
                               amount=Decimal("60"), date="2026-11-12")
        Budget.objects.create(user=self.user, category=self.food,
                              monthly_limit=Decimal("200"))

        r = self.client.get("/api/summary/?month=2026-11")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["total_spent"], Decimal("160"))

        r = self.client.get("/api/budget-alerts/?month=2026-11")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["budgets"][0]["status"], "warning")