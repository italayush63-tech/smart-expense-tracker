from django.contrib.auth.models import User
from rest_framework import generics, viewsets
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import RegisterSerializer
from rest_framework import viewsets
from .models import Category, Expense, Budget
from .serializers import CategorySerializer , ExpenseSerializer, BudgetSerializer
from datetime import date 
from django.db.models import Sum  
from rest_framework import filters
from django_filters.rest_framework import DjangoFilterBackend
from .filters import ExpenseFilter
from rest_framework import serializers
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, inline_serializer, OpenApiParameter

class FriendlyTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        try:
            return super().validate(attrs)
        except AuthenticationFailed:
            raise AuthenticationFailed(
                "Wrong username or password. Use demo / demo12345 to explore, "
                "or register a new account."
            )


class FriendlyTokenObtainPairView(TokenObtainPairView):
    serializer_class = FriendlyTokenObtainPairSerializer


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

class MeView(APIView):
    @extend_schema(
        responses=inline_serializer(
            "Me",
            fields={
                "id": serializers.IntegerField(),
                "username": serializers.CharField(),
                "email": serializers.EmailField(),
            },
        )
    )
    def get(self, request):
        u = request.user
        return Response({"id": u.id, "username": u.username, "email": u.email})

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.none()
    serializer_class = CategorySerializer

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ExpenseViewSet(viewsets.ModelViewSet):
    queryset = Expense.objects.none()
    serializer_class = ExpenseSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = ExpenseFilter
    search_fields = ["title", "note"]
    ordering_fields = ["date", "amount"]

    def get_queryset(self):
        return (
            Expense.objects.filter(user=self.request.user)
            .select_related("category")
            .order_by("-date", "-id")
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user) 
   
MONTH_PARAM = OpenApiParameter(
    "month", OpenApiTypes.STR,
    description="Month as YYYY-MM, for example 2026-11. Defaults to the current month.",
)

def get_year_month(request):
    month = request.query_params.get("month")  # e.g. 2026-11
    try:
        year, mon = map(int, month.split("-"))
        if not 1 <= mon <= 12:
            raise ValueError
    except (ValueError, AttributeError):
        today = date.today()
        year, mon = today.year, today.month
    return year, mon


class BudgetViewSet(viewsets.ModelViewSet):
    queryset = Budget.objects.none()
    serializer_class = BudgetSerializer

    def get_queryset(self):
        return Budget.objects.filter(user=self.request.user).select_related("category")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class SummaryView(APIView):
    @extend_schema(
        parameters=[MONTH_PARAM],
        responses=OpenApiTypes.OBJECT,
    )
    def get(self, request):
        year, mon = get_year_month(request)
        qs = Expense.objects.filter(
            user=request.user, date__year=year, date__month=mon
        )
        total = qs.aggregate(total=Sum("amount"))["total"] or 0
        by_category = (
            qs.values("category__name")
            .annotate(total=Sum("amount"))
            .order_by("-total")
        )
        return Response({
            "month": f"{year}-{mon:02d}",
            "total_spent": total,
            "expense_count": qs.count(),
            "by_category": [
                {"category": r["category__name"] or "Uncategorized", "total": r["total"]}
                for r in by_category
            ],
        })


class BudgetAlertsView(APIView):
    @extend_schema(
        parameters=[MONTH_PARAM],
        responses=OpenApiTypes.OBJECT,
    )
    def get(self, request):
        year, mon = get_year_month(request)
        alerts = []
        budgets = Budget.objects.filter(user=request.user).select_related("category")
        for b in budgets:
            spent = (
                Expense.objects.filter(
                    user=request.user,
                    category=b.category,
                    date__year=year,
                    date__month=mon,
                ).aggregate(total=Sum("amount"))["total"]
                or 0
            )
            percent = round(spent / b.monthly_limit * 100, 1)
            if percent >= 100:
                status = "exceeded"
            elif percent >= 80:
                status = "warning"
            else:
                status = "ok"
            alerts.append({
                "category": b.category.name,
                "limit": b.monthly_limit,
                "spent": spent,
                "percent_used": percent,
                "status": status,
            })
        return Response({"month": f"{year}-{mon:02d}", "budgets": alerts})         