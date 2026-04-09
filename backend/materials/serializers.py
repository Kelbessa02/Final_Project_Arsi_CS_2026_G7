from rest_framework import serializers
from accounts.models import CommunicationDevice, Weapon, TransportationTool, PersonalProtectiveEquipment, Assignment
from accounts.models import User

class MaterialSerializer(serializers.ModelSerializer):
    class Meta:
        fields = ['id', 'name', 'serial_number', 'model', 'status', 'date_added']
        abstract = True

class CommunicationDeviceSerializer(MaterialSerializer):
    class Meta(MaterialSerializer.Meta):
        model = CommunicationDevice

class WeaponSerializer(MaterialSerializer):
    class Meta(MaterialSerializer.Meta):
        model = Weapon

class TransportationToolSerializer(MaterialSerializer):
    class Meta(MaterialSerializer.Meta):
        model = TransportationTool

class PersonalProtectiveEquipmentSerializer(MaterialSerializer):
    class Meta(MaterialSerializer.Meta):
        model = PersonalProtectiveEquipment

class AssignmentSerializer(serializers.ModelSerializer):
    material_details = serializers.SerializerMethodField()

    class Meta:
        model = Assignment
        fields = ['id', 'user', 'material_type', 'material_id', 'assigned_date', 'status', 'material_details']

    def get_material_details(self, obj):
        material = obj.get_material()
        return {
            'name': material.name,
            'serial_number': material.serial_number,
            'model': material.model,
        }

class ManagerReportSerializer(serializers.Serializer):
    manager_id = serializers.IntegerField()
    manager_name = serializers.CharField()
    username = serializers.CharField()
    registered_materials = serializers.ListField(child=serializers.DictField())
    assigned_materials = serializers.ListField(child=serializers.DictField())

class UserReportSerializer(serializers.ModelSerializer):
    assignments = AssignmentSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = ['id', 'full_name', 'username', 'phone', 'gender', 'officer_level', 'assignments']