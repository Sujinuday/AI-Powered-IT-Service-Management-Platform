
from django.urls import path

from .views import (
    RegisterView,
    CurrentUserView,
    EngineerListView,
    AdminUserListView,
    AdminUserStatusUpdateView,
    AdminUserRoleUpdateView,
)

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),

    path("login/", TokenObtainPairView.as_view(), name="login"),

    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    path("me/", CurrentUserView.as_view(), name="current_user"),

    path("engineers/", EngineerListView.as_view(), name="engineer-list"),

    path("admin/users/", AdminUserListView.as_view(), name="admin-user-list"),

    path(
        "admin/users/<int:pk>/status/",
        AdminUserStatusUpdateView.as_view(),
        name="admin-user-status-update"
    ),

    path(
        "admin/users/<int:pk>/role/",
        AdminUserRoleUpdateView.as_view(),
        name="admin-user-role-update"
    ),
]
