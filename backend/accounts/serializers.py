from rest_framework import serializers
from .models import User, UserEquipment

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'full_name', 'username', 'email', 'phone', 'gender', 'officer_level', 'role']

class RegisterManagerSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=100)
    phone = serializers.CharField(max_length=15)
    gender = serializers.ChoiceField(choices=['M', 'F'])
    officer_level = serializers.ChoiceField(choices=['commissioner', 'inspector', 'commander', 'sajin'])
    email = serializers.EmailField(required=False, allow_blank=True)

    def create(self, validated_data):
        last_manager = User.objects.filter(role='manager').order_by('-id').first()
        last_num = 0
        if last_manager and last_manager.username:
            import re
            match = re.search(r'\d+', last_manager.username)
            if match:
                last_num = int(match.group())
        new_num = last_num + 1
        userid = f"M{new_num:04d}"
        password = "Manager@000"

        user = User.objects.create_user(
            username=userid,
            password=password,
            role='manager',
            full_name=validated_data['full_name'],
            phone=validated_data['phone'],
            gender=validated_data['gender'],
            officer_level=validated_data['officer_level'],
            email=validated_data.get('email', '')
        )
        return user

class RegisterUserSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=100)
    phone = serializers.CharField(max_length=15)
    gender = serializers.ChoiceField(choices=['M', 'F'])
    officer_level = serializers.ChoiceField(choices=['commissioner', 'inspector', 'commander', 'sajin'])
    email = serializers.EmailField(required=False, allow_blank=True)
    communication_device = serializers.ChoiceField(choices=['active', 'inactive'], default='active')
    transportation_tool = serializers.ChoiceField(choices=['active', 'inactive'], default='active')
    personal_protective_equipment = serializers.ChoiceField(choices=['active', 'inactive'], default='active')
    weapon = serializers.ChoiceField(choices=['active', 'inactive'], default='active')

    def create(self, validated_data):
        last_user = User.objects.filter(role='user').order_by('-id').first()
        last_num = 0
        if last_user and last_user.username:
            import re
            match = re.search(r'\d+', last_user.username)
            if match:
                last_num = int(match.group())
        new_num = last_num + 1
        userid = f"U{new_num:04d}"
        password = "User@000"

        user = User.objects.create_user(
            username=userid,
            password=password,
            role='user',
            full_name=validated_data['full_name'],
            phone=validated_data['phone'],
            gender=validated_data['gender'],
            officer_level=validated_data['officer_level'],
            email=validated_data.get('email', '')
        )
        UserEquipment.objects.create(
            user=user,
            communication_device=validated_data['communication_device'],
            transportation_tool=validated_data['transportation_tool'],
            personal_protective_equipment=validated_data['personal_protective_equipment'],
            weapon=validated_data['weapon']
        )
        return user