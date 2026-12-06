from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import RegisterView, MeView, CategoryViewSet, ExpenseViewSet, BudgetViewSet, SummaryView, BudgetAlertsView

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="category")
router.register("expenses", ExpenseViewSet, basename="expense")
router.register("budgets", BudgetViewSet, basename="budget")

urlpatterns = [
    path("register/", RegisterView.as_view()),
    path("me/", MeView.as_view()),
    path("summary/", SummaryView.as_view()),
    path("budget-alerts/", BudgetAlertsView.as_view()),
] + router.urls