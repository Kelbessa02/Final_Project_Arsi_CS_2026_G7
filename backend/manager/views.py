from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from accounts.models import User, CommunicationDevice, Weapon, TransportationTool, PersonalProtectiveEquipment, Assignment
from accounts.serializers import UserSerializer
from .serializers import (
    CommunicationDeviceSerializer, WeaponSerializer,
    TransportationToolSerializer, PersonalProtectiveEquipmentSerializer
)
from user_requests.models import UserRequest
import openai
from django.conf import settings

openai.api_key = settings.OPENAI_API_KEY

# ------------------- Material Register -------------------
class MaterialListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, category):
        if request.user.role != 'manager':
            return Response({'error': 'Not authorized'}, status=403)
        model_map = {
            'communication': CommunicationDevice,
            'weapon': Weapon,
            'transport': TransportationTool,
            'ppe': PersonalProtectiveEquipment,
        }
        serializer_map = {
            'communication': CommunicationDeviceSerializer,
            'weapon': WeaponSerializer,
            'transport': TransportationToolSerializer,
            'ppe': PersonalProtectiveEquipmentSerializer,
        }
        if category not in model_map:
            return Response({'error': 'Invalid category'}, status=400)
        items = model_map[category].objects.all()
        serializer = serializer_map[category](items, many=True)
        return Response(serializer.data)

    def post(self, request, category):
        if request.user.role != 'manager':
            return Response({'error': 'Not authorized'}, status=403)
        model_map = {
            'communication': CommunicationDevice,
            'weapon': Weapon,
            'transport': TransportationTool,
            'ppe': PersonalProtectiveEquipment,
        }
        serializer_map = {
            'communication': CommunicationDeviceSerializer,
            'weapon': WeaponSerializer,
            'transport': TransportationToolSerializer,
            'ppe': PersonalProtectiveEquipmentSerializer,
        }
        if category not in model_map:
            return Response({'error': 'Invalid category'}, status=400)
        serializer = serializer_map[category](data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)

class MaterialDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, category, pk):
        model_map = {
            'communication': CommunicationDevice,
            'weapon': Weapon,
            'transport': TransportationTool,
            'ppe': PersonalProtectiveEquipment,
        }
        if category not in model_map:
            return None
        try:
            return model_map[category].objects.get(pk=pk)
        except:
            return None

    def put(self, request, category, pk):
        if request.user.role != 'manager':
            return Response({'error': 'Not authorized'}, status=403)
        obj = self.get_object(category, pk)
        if not obj:
            return Response({'error': 'Not found'}, status=404)
        serializer_map = {
            'communication': CommunicationDeviceSerializer,
            'weapon': WeaponSerializer,
            'transport': TransportationToolSerializer,
            'ppe': PersonalProtectiveEquipmentSerializer,
        }
        serializer = serializer_map[category](obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

    def delete(self, request, category, pk):
        if request.user.role != 'manager':
            return Response({'error': 'Not authorized'}, status=403)
        obj = self.get_object(category, pk)
        if not obj:
            return Response({'error': 'Not found'}, status=404)
        obj.delete()
        return Response({'message': 'Deleted'})

# ------------------- Availability -------------------
class AvailableMaterialsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != 'manager':
            return Response({'error': 'Not authorized'}, status=403)
        materials = []
        for model_class, category in [
            (CommunicationDevice, 'communication'),
            (Weapon, 'weapon'),
            (TransportationTool, 'transport'),
            (PersonalProtectiveEquipment, 'ppe')
        ]:
            for mat in model_class.objects.filter(status='active'):
                assigned = Assignment.objects.filter(
                    material_type=category,
                    material_id=mat.id,
                    status__in=['pending', 'accepted']
                ).exists()
                if not assigned:
                    materials.append({
                        'id': mat.id,
                        'category': category,
                        'name': mat.name,
                        'serial_number': mat.serial_number,
                        'model': mat.model,
                    })
        return Response(materials)

# ------------------- Assignment Management -------------------
class CreateAssignmentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if request.user.role != 'manager':
            return Response({'error': 'Not authorized'}, status=403)
        user_id = request.data.get('user_id')
        material_category = request.data.get('material_category')
        material_id = request.data.get('material_id')
        try:
            user = User.objects.get(id=user_id, role='user')
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=404)
        model_map = {
            'communication': CommunicationDevice,
            'weapon': Weapon,
            'transport': TransportationTool,
            'ppe': PersonalProtectiveEquipment,
        }
        if material_category not in model_map:
            return Response({'error': 'Invalid category'}, status=400)
        try:
            material = model_map[material_category].objects.get(id=material_id, status='active')
        except:
            return Response({'error': 'Material not available'}, status=404)
        if Assignment.objects.filter(material_type=material_category, material_id=material_id, status__in=['pending','accepted']).exists():
            return Response({'error': 'Material already assigned'}, status=400)
        assignment = Assignment.objects.create(
            user=user,
            material_type=material_category,
            material_id=material_id,
            status='pending'
        )
        return Response({'message': 'Assignment created', 'assignment_id': assignment.id}, status=201)

# ------------------- View Assignments -------------------
class AssignmentsListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != 'manager':
            return Response({'error': 'Not authorized'}, status=403)
        assignments = Assignment.objects.all().order_by('-assigned_date')
        data = []
        for a in assignments:
            material = a.get_material()
            data.append({
                'id': a.id,
                'user_name': a.user.full_name,
                'user_id': a.user.username,
                'material_type': a.material_type,
                'material_name': material.name,
                'serial_number': material.serial_number,
                'model': material.model,
                'assigned_date': a.assigned_date,
                'status': a.status,
            })
        return Response(data)

# ------------------- AI Report -------------------
class GenerateReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != 'manager':
            return Response({'error': 'Not authorized'}, status=403)
        materials = []
        for model_class in [CommunicationDevice, Weapon, TransportationTool, PersonalProtectiveEquipment]:
            for m in model_class.objects.all():
                materials.append(f"{m.name} (SN:{m.serial_number}) status:{m.status}")
        assignments = Assignment.objects.all()
        assign_summary = [f"{a.user.full_name} assigned {a.get_material().name} status:{a.status}" for a in assignments]
        if not materials and not assign_summary:
            return Response({'report': 'No data available to generate report.'})
        try:
            prompt = f"""
            Generate a concise, professional asset management report for a manager.
            Materials summary: {materials[:100]}
            Assignments summary: {assign_summary[:100]}
            Highlight any inactive items, anomalies, and recommendations.
            """
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500
            )
            report = response.choices[0].message.content
        except Exception as e:
            report = f"AI report generation failed: {str(e)}. Please check your API key."
        return Response({'report': report})

# ------------------- Personal Settings -------------------
class GetProfileView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        user = request.user
        return Response({
            'full_name': user.full_name,
            'phone': user.phone,
            'gender': user.gender,
            'officer_level': user.officer_level,
            'bio': user.bio,
            'education': user.education,
            'work_experience': user.work_experience,
        })

class UpdateProfileView(APIView):
    permission_classes = [IsAuthenticated]
    def put(self, request):
        if request.user.role != 'manager':
            return Response({'error': 'Not authorized'}, status=403)
        user = request.user
        user.full_name = request.data.get('full_name', user.full_name)
        user.phone = request.data.get('phone', user.phone)
        user.gender = request.data.get('gender', user.gender)
        user.officer_level = request.data.get('officer_level', user.officer_level)
        user.bio = request.data.get('bio', user.bio)
        user.education = request.data.get('education', user.education)
        user.work_experience = request.data.get('work_experience', user.work_experience)
        user.save()
        return Response({'message': 'Profile updated'})

class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        if request.user.role != 'manager':
            return Response({'error': 'Not authorized'}, status=403)
        user = request.user
        old = request.data.get('old_password')
        new = request.data.get('new_password')
        if not user.check_password(old):
            return Response({'error': 'Wrong old password'}, status=400)
        user.set_password(new)
        user.save()
        return Response({'message': 'Password changed'})

# ------------------- List Users (for assignment dropdown) -------------------
class UsersListView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        if request.user.role != 'manager':
            return Response({'error': 'Not authorized'}, status=403)
        users = User.objects.filter(role='user')
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data)

# ------------------- Send Request to Admin -------------------
class SendRequestView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        if request.user.role != 'manager':
            return Response({'error': 'Not authorized'}, status=403)
        recipient_role = request.data.get('recipient_role', 'admin')
        request_type = request.data.get('request_type', 'comment')
        subject = request.data.get('subject', '')
        message = request.data.get('message')
        attachment = request.FILES.get('attachment')
        if not message:
            return Response({'error': 'Message required'}, status=400)
        req = UserRequest.objects.create(
            sender=request.user,
            recipient_role=recipient_role,
            request_type=request_type,
            subject=subject,
            message=message,
            attachment=attachment
        )
        return Response({'message': 'Request sent', 'id': req.id}, status=201)

#asssigmnent views
class CreateAssignmentView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        if request.user.role != 'manager':
            return Response({'error': 'Not authorized'}, status=403)
        user_id = request.data.get('user_id')
        material_category = request.data.get('material_category')
        material_id = request.data.get('material_id')
        try:
            user = User.objects.get(id=user_id, role='user')
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=404)
        model_map = {
            'communication': CommunicationDevice,
            'weapon': Weapon,
            'transport': TransportationTool,
            'ppe': PersonalProtectiveEquipment,
        }
        if material_category not in model_map:
            return Response({'error': 'Invalid category'}, status=400)
        try:
            material = model_map[material_category].objects.get(id=material_id, status='active')
        except:
            return Response({'error': 'Material not available'}, status=404)
        if Assignment.objects.filter(material_type=material_category, material_id=material_id, status__in=['pending','accepted']).exists():
            return Response({'error': 'Material already assigned'}, status=400)
        assignment = Assignment.objects.create(
            user=user,
            material_type=material_category,
            material_id=material_id,
            status='pending'
        )
        return Response({'message': 'Assignment created', 'assignment_id': assignment.id}, status=201)