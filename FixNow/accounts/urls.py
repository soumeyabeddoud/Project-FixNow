from django.urls import path
from .views import (
    AccountsRootView,
    RegisterView,
    LoginTokenView,
    RefreshTokenView,
    ProfileView,
    PasswordChangeView,
    AdminAccountCreateView,
)

urlpatterns = [
    path('', AccountsRootView.as_view(), name='accounts-root'),
    path('register/', RegisterView.as_view(), name='register'),

    path('login/', LoginTokenView.as_view(), name="login"),
    path('refresh/', RefreshTokenView.as_view(), name="token-refresh"),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('password/change/', PasswordChangeView.as_view(), name='password-change'),
    path('admin/create/', AdminAccountCreateView.as_view(), name='admin-account-create'),
]
