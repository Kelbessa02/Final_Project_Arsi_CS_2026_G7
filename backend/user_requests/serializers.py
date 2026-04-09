from rest_framework import serializers
from .models import UserRequest

class UserRequestSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.full_name', read_only=True)
    sender_username = serializers.CharField(source='sender.username', read_only=True)

    class Meta:
        model = UserRequest
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'status', 'admin_reply', 'reply_attachment']

class RequestReplySerializer(serializers.Serializer):
    admin_reply = serializers.CharField(required=True)
    reply_attachment = serializers.FileField(required=False)