from django.urls import path
from . import views

urlpatterns = [
    path('', views.api_root, name='api-root'),
    path('analyze/', views.analyze_tasks_view, name='analyze-tasks'),
    path('suggest/', views.suggest_tasks_view, name='suggest-tasks'),
]