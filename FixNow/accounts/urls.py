from django.urls import path
from .views import RegisterView, UserDetailView, UserListView

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from .views import RegisterView, CustomTokenObtainPairView


urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),

    path('login/', CustomTokenObtainPairView.as_view(), name='login'),
    path('refresh/', TokenRefreshView.as_view(), name='refresh'),
    path('users/', UserListView.as_view()),
    path('users/<int:pk>/', UserDetailView.as_view())
]
