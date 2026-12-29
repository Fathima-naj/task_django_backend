from rest_framework.authentication import SessionAuthentication
from rest_framework_simplejwt.authentication import JWTAuthentication


class CookieJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        access_token = request.COOKIES.get('access')
        if not access_token:
            return super().authenticate(request)

        validated_token = self.get_validated_token(access_token)
        user = self.get_user(validated_token)
        SessionAuthentication().enforce_csrf(request)
        return user, validated_token
