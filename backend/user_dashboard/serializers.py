from rest_framework import serializers
from accounts.models import User, Assignment

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'full_name', 'username', 'phone', 'gender', 'officer_level', 'bio', 'education', 'work_experience']

class PendingAssignmentSerializer(serializers.ModelSerializer):
    material_name = serializers.SerializerMethodField()
    serial_number = serializers.SerializerMethodField()
    model = serializers.SerializerMethodField()

    class Meta:
        model = Assignment
        fields = ['id', 'material_type', 'material_id', 'assigned_date', 'material_name', 'serial_number', 'model']

    def get_material_name(self, obj):
        return obj.get_material().name

    def get_serial_number(self, obj):
        return obj.get_material().serial_number

    def get_model(self, obj):
        return obj.get_material().model

class AcceptedAssignmentSerializer(PendingAssignmentSerializer):
    pass  # same fields