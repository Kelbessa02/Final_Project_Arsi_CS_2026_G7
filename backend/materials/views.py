from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from accounts.models import User
from .serializers import ManagerReportSerializer, UserReportSerializer
from accounts.models import CommunicationDevice, Weapon, TransportationTool, PersonalProtectiveEquipment, Assignment
class ManagerReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        managers = User.objects.filter(role='manager')
        report_data = []
        for manager in managers:
            # Registered materials – all materials (you can filter by creator later if you add a created_by field)
            registered = []
            for model_class in [CommunicationDevice, Weapon, TransportationTool, PersonalProtectiveEquipment]:
                for mat in model_class.objects.all():
                    registered.append({
                        'type': model_class.__name__,
                        'name': mat.name,
                        'serial_number': mat.serial_number,
                        'model': mat.model,
                        'status': mat.status,
                        'date_added': mat.date_added,
                    })
            # Assigned materials – all assignments (could be filtered by manager if needed)
            assigned = []
            for ass in Assignment.objects.all():
                mat = ass.get_material()
                assigned.append({
                    'user': ass.user.full_name,
                    'material_type': ass.material_type,
                    'material_name': mat.name,
                    'serial_number': mat.serial_number,
                    'assigned_date': ass.assigned_date,
                    'status': ass.status,
                })
            report_data.append({
                'manager_id': manager.id,
                'manager_name': manager.full_name,
                'username': manager.username,
                'registered_materials': registered,
                'assigned_materials': assigned,
            })
        serializer = ManagerReportSerializer(report_data, many=True)
        return Response(serializer.data)

class UserReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        users = User.objects.filter(role='user')
        serializer = UserReportSerializer(users, many=True)
        return Response(serializer.data)