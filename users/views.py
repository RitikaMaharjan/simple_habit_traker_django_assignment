
from rest_framework import generics
from .serializers import UserRegisterSerializer
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from django.contrib.auth import logout
from django.shortcuts import redirect

class RegisterView(generics.CreateAPIView):
    serializer_class = UserRegisterSerializer



class LoginView(ObtainAuthToken):
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        token = Token.objects.get(key=response.data['token'])
        return Response({
            'token': token.key,
            'user_id': token.user_id,
            'email': token.user.email
        })
def logout_view(request):
    logout(request)
    return redirect('login')