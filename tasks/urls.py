from django.urls import path, include
from django.views.decorators.csrf import csrf_protect

from rest_framework.routers import DefaultRouter

from .views import (
    RegisterView,
    SessionLoginView,
    SessionLogoutView,
    JWTLogoutView,
    CookieTokenObtainPairView,
    CookieTokenRefreshView,
    csrf_cookie,
    TaskViewSet,
    AdminUserListView
)

def csrf_protected(view):
    protected_view = csrf_protect(view)
    protected_view.csrf_exempt = False
    return protected_view


router = DefaultRouter()

router.register(
    r'tasks',
    TaskViewSet,
    basename='task'
)


urlpatterns = [

    # Registration
    path('register/', RegisterView.as_view()),

    # Session Authentication
    path('session/login/', SessionLoginView.as_view()),
    path('session/logout/', SessionLogoutView.as_view()),

    # JWT Authentication
    path('csrf/', csrf_cookie),
    path('login/', csrf_protected(CookieTokenObtainPairView.as_view())),
    path('token/refresh/', csrf_protected(CookieTokenRefreshView.as_view())),
    path('logout/', csrf_protected(JWTLogoutView.as_view())),

    # Admin
    path('admin/users/', AdminUserListView.as_view()),

    # Task CRUD
    path('', include(router.urls)),
]