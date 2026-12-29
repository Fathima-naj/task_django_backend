from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, viewsets
from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
    IsAdminUser
)

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import (
    TokenObtainPairSerializer,
    TokenRefreshSerializer,
)
from rest_framework_simplejwt.settings import api_settings

from .models import Task
from .serializers import RegisterSerializer, TaskSerializer


def set_auth_cookies(response, access_token, refresh_token=None):
    response.set_cookie(
        'access',
        access_token,
        max_age=int(api_settings.ACCESS_TOKEN_LIFETIME.total_seconds()),
        httponly=True,
        secure=not settings.DEBUG,
        samesite='Lax',
        path='/',
    )

    if refresh_token:
        response.set_cookie(
            'refresh',
            refresh_token,
            max_age=int(api_settings.REFRESH_TOKEN_LIFETIME.total_seconds()),
            httponly=True,
            secure=not settings.DEBUG,
            samesite='Lax',
            path='/api/',
        )


def clear_auth_cookies(response):
    response.set_cookie(
        'access',
        value='',
        max_age=0,
        expires='Thu, 01 Jan 1970 00:00:00 GMT',
        path='/',
        secure=not settings.DEBUG,
        samesite='Lax',
    )
    response.set_cookie(
        'refresh',
        value='',
        max_age=0,
        expires='Thu, 01 Jan 1970 00:00:00 GMT',
        path='/api/',
        secure=not settings.DEBUG,
        samesite='Lax',
    )


@ensure_csrf_cookie
@require_GET
def csrf_cookie(request):
    return JsonResponse({'detail': 'CSRF cookie set'})


class RegisterView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():

            serializer.save()

            return Response(
                {
                    'message': 'Registration successful'
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

class SessionLoginView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return Response({
                'message': 'Session login successful'
            })

        return Response(
            {'error': 'Invalid username or password'},
            status=status.HTTP_401_UNAUTHORIZED
        )

class SessionLogoutView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        logout(request)

        return Response({
            'message': 'Session logout successful'
        })

class CookieTokenObtainPairView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = TokenObtainPairSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        response = Response({'message': 'Login successful'})
        set_auth_cookies(
            response,
            serializer.validated_data['access'],
            serializer.validated_data['refresh'],
        )
        return response


class CookieTokenRefreshView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):
        refresh_token = request.COOKIES.get('refresh')
        if not refresh_token:
            return Response(
                {'error': 'Refresh token is required'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        serializer = TokenRefreshSerializer(data={'refresh': refresh_token})
        serializer.is_valid(raise_exception=True)

        response = Response({'message': 'Token refreshed'})
        set_auth_cookies(
            response,
            serializer.validated_data['access'],
            serializer.validated_data.get('refresh'),
        )
        return response


class JWTLogoutView(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        refresh_token = request.COOKIES.get('refresh')
        if refresh_token:
            try:
                RefreshToken(refresh_token).blacklist()
            except TokenError:
                pass

        response = Response({'message': 'Logout successful'})
        clear_auth_cookies(response)
        return response

class TaskViewSet(viewsets.ModelViewSet):

    serializer_class = TaskSerializer

    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        user = self.request.user

        # Admin can access all tasks
        if user.is_staff:
            return Task.objects.all()

        # Normal user can access only their tasks
        return Task.objects.filter(user=user)

    def perform_create(self, serializer):

        serializer.save(user=self.request.user)

class AdminUserListView(APIView):

    permission_classes = [IsAdminUser]

    def get(self, request):

        users = User.objects.all().values(
            'id',
            'username',
            'email',
            'is_staff'
        )

        return Response(users)

