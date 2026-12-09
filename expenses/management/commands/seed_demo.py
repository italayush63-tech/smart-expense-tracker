from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from expenses.models import Budget, Category, Expense

CATEGORIES = [
    ("Food", 12000),
    ("Transport", 5000),
    ("Shopping", 15000),
    ("Bills", 8000),
    ("Entertainment", 6000),
]

SAMPLE = [
    ("Food", "Groceries - BigBasket", 2340, 2),
    ("Food", "Dinner at Social", 1850, 4),
    ("Food", "Coffee beans", 620, 6),
    ("Food", "Lunch with team", 940, 9),
    ("Transport", "Uber to office", 380, 3),
    ("Transport", "Metro card recharge", 500, 7),
    ("Transport", "Fuel", 2200, 11),
    ("Shopping", "Running shoes", 4499, 5),
    ("Shopping", "Headphones", 2799, 8),
    ("Shopping", "Winter jacket", 3599, 12),
    ("Bills", "Electricity", 1870, 1),
    ("Bills", "Broadband", 999, 10),
    ("Bills", "Mobile recharge", 359, 13),
    ("Entertainment", "Movie tickets", 700, 6),
    ("Entertainment", "Spotify", 119, 9),
    ("Entertainment", "Concert", 2500, 14),
    ("Food", "Weekend brunch", 1250, 16),
    ("Transport", "Airport cab", 780, 18),
]


class Command(BaseCommand):
    help = "Create the demo account with sample expenses (idempotent)."

    def handle(self, *args, **options):
        user, _ = User.objects.get_or_create(
            username="demo", defaults={"email": "demo@example.com"}
        )
        user.set_password("demo12345")
        user.save()

        cats = {}
        for name, limit in CATEGORIES:
            cat, _ = Category.objects.get_or_create(user=user, name=name)
            cats[name] = cat
            Budget.objects.get_or_create(
                user=user, category=cat, defaults={"monthly_limit": limit}
            )

        if Expense.objects.filter(user=user).exists():
            self.stdout.write("demo data already present")
            return

        today = date.today()
        for name, title, amount, days_ago in SAMPLE:
            d = today - timedelta(days=days_ago)
            if d.month != today.month:
                d = today.replace(day=max(1, today.day - (days_ago % max(1, today.day))))
            Expense.objects.create(
                user=user, category=cats[name], title=title, amount=amount, date=d
            )
        self.stdout.write(f"seeded {Expense.objects.filter(user=user).count()} expenses")
