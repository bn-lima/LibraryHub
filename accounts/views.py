from rest_framework.views import APIView
from .serializers import RegisterSerializer
from rest_framework import permissions, status
from rest_framework.response import Response

class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "Account created successfully"}, status=status.HTTP_201_CREATED)