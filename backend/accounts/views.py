from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .models import User, UserEquipment
from .serializers import UserSerializer, RegisterManagerSerializer, RegisterUserSerializer

# Custom token view
class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        data['role'] = self.user.role
        return data

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

# Manager views
class RegisterManagerView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        serializer = RegisterManagerSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({'message': 'Manager created', 'username': user.username, 'password': 'Manager@000'}, status=201)
        return Response(serializer.errors, status=400)

class ListManagersView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        managers = User.objects.filter(role='manager')
        serializer = UserSerializer(managers, many=True)
        return Response(serializer.data)

class UpdateManagerView(APIView):
    permission_classes = [IsAuthenticated]
    def put(self, request, user_id):
        try:
            user = User.objects.get(id=user_id, role='manager')
        except User.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)
        user.phone = request.data.get('phone', user.phone)
        user.gender = request.data.get('gender', user.gender)
        user.officer_level = request.data.get('officer_level', user.officer_level)
        user.email = request.data.get('email', user.email)
        user.save()
        return Response({'message': 'Updated'})

class DeleteManagerView(APIView):
    permission_classes = [IsAuthenticated]
    def delete(self, request, user_id):
        try:
            user = User.objects.get(id=user_id, role='manager')
            user.delete()
            return Response({'message': 'Deleted'})
        except User.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)

class ResetManagerPasswordView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, user_id):
        try:
            user = User.objects.get(id=user_id, role='manager')
            user.set_password('Manager@000')
            user.save()
            return Response({'message': 'Password reset'})
        except User.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)

# User views (similar structure)
class RegisterUserView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        serializer = RegisterUserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({'message': 'User created', 'username': user.username, 'password': 'User@000'}, status=201)
        return Response(serializer.errors, status=400)

class ListUsersView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        users = User.objects.filter(role='user')
        data = []
        for user in users:
            eq = UserEquipment.objects.filter(user=user).first()
            data.append({
                'id': user.id,
                'full_name': user.full_name,
                'username': user.username,
                'phone': user.phone,
                'gender': user.gender,
                'officer_level': user.officer_level,
                'role': user.role,
                'email': user.email,
                'communication_device': eq.communication_device if eq else 'inactive',
                'transportation_tool': eq.transportation_tool if eq else 'inactive',
                'personal_protective_equipment': eq.personal_protective_equipment if eq else 'inactive',
                'weapon': eq.weapon if eq else 'inactive',
            })
        return Response(data)

class UpdateUserView(APIView):
    permission_classes = [IsAuthenticated]
    def put(self, request, user_id):
        try:
            user = User.objects.get(id=user_id, role='user')
        except User.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)
        user.phone = request.data.get('phone', user.phone)
        user.gender = request.data.get('gender', user.gender)
        user.officer_level = request.data.get('officer_level', user.officer_level)
        user.email = request.data.get('email', user.email)
        user.save()
        eq, _ = UserEquipment.objects.get_or_create(user=user)
        eq.communication_device = request.data.get('communication_device', eq.communication_device)
        eq.transportation_tool = request.data.get('transportation_tool', eq.transportation_tool)
        eq.personal_protective_equipment = request.data.get('personal_protective_equipment', eq.personal_protective_equipment)
        eq.save()
        return Response({'message': 'Updated'})

class DeleteUserView(APIView):
    permission_classes = [IsAuthenticated]
    def delete(self, request, user_id):
        try:
            user = User.objects.get(id=user_id, role='user')
            user.delete()
            return Response({'message': 'Deleted'})
        except User.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)

class ResetUserPasswordView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, user_id):
        try:
            user = User.objects.get(id=user_id, role='user')
            user.set_password('User@000')
            user.save()
            return Response({'message': 'Password reset'})
        except User.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)