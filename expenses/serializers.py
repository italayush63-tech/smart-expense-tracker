from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Category, Expense, Budget

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]

    DEFAULT_CATEGORIES = [
        ("Food", 12000),
        ("Transport", 5000),
        ("Shopping", 15000),
        ("Bills", 8000),
        ("Entertainment", 6000),
    ]

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        # A brand new account with no categories cannot add an expense,
        # so start every account with the usual set and a budget for each.
        for name, limit in self.DEFAULT_CATEGORIES:
            category = Category.objects.create(user=user, name=name)
            Budget.objects.create(
                user=user, category=category, monthly_limit=limit
            )
        return user
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class ExpenseSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Expense
        fields = ["id", "title", "amount", "date", "note", "category", "category_name"]

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than 0.")
        return value

    def validate_category(self, value):
        if value and value.user != self.context["request"].user:
            raise serializers.ValidationError("Invalid category.")
        return value    

class BudgetSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Budget
        fields = ["id", "category", "category_name", "monthly_limit"]

    def validate_category(self, value):
        if value.user != self.context["request"].user:
            raise serializers.ValidationError("Invalid category.")
        return value    