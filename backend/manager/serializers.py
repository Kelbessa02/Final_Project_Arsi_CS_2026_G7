from rest_framework import serializers
from accounts.models import CommunicationDevice, Weapon, TransportationTool, PersonalProtectiveEquipment

class CommunicationDeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = CommunicationDevice
        fields = ['id', 'name', 'serial_number', 'model', 'status', 'date_added']

class WeaponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Weapon
        fields = ['id', 'name', 'serial_number', 'model', 'status', 'date_added']

class TransportationToolSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransportationTool
        fields = ['id', 'name', 'serial_number', 'model', 'status', 'date_added']

class PersonalProtectiveEquipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PersonalProtectiveEquipment
        fields = ['id', 'name', 'serial_number', 'model', 'status', 'date_added']