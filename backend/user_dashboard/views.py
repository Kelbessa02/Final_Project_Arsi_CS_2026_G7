from django.shortcuts import render

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from accounts.models import User, Assignment
from user_requests.models import UserRequest
from .serializers import UserProfileSerializer, PendingAssignmentSerializer, AcceptedAssignmentSerializer
from django.contrib.auth import authenticate

class GetProfileView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)

class UpdateProfileView(APIView):
    permission_classes = [IsAuthenticated]
    def put(self, request):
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
        user = request.user
        old = request.data.get('old_password')
        new = request.data.get('new_password')
        if not user.check_password(old):
            return Response({'error': 'Wrong old password'}, status=400)
        user.set_password(new)
        user.save()
        return Response({'message': 'Password changed'})

class SendRequestView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        recipient_role = request.data.get('recipient_role')  # 'admin' or 'manager'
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

class PendingAssignmentsView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        assignments = Assignment.objects.filter(user=request.user, status='pending')
        serializer = PendingAssignmentSerializer(assignments, many=True)
        return Response(serializer.data)

class AcceptAssignmentView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, assignment_id):
        user = request.user
        password = request.data.get('password')
        if not user.check_password(password):
            return Response({'error': 'Invalid password'}, status=400)
        try:
            assignment = Assignment.objects.get(id=assignment_id, user=user, status='pending')
        except Assignment.DoesNotExist:
            return Response({'error': 'Assignment not found'}, status=404)
        assignment.status = 'accepted'
        assignment.save()
        # Update the material's status to 'active' (as per blueprint)
        material = assignment.get_material()
        material.status = 'active'
        material.save()
        return Response({'message': 'Assignment accepted'})

class AcceptedAssignmentsView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        assignments = Assignment.objects.filter(user=request.user, status='accepted')
        serializer = AcceptedAssignmentSerializer(assignments, many=True)
        return Response(serializer.data)

# AI tip endpoint (optional, uses free Hugging Face or fallback)
import requests
from django.conf import settings

class AITipView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        # Simple fallback if no API key
        tips = [
            "Always verify the serial number before accepting equipment.",
            "Report any damaged items immediately to your manager.",
            "Keep your password secure and change it regularly.",
            "You can attach files when sending requests to admin.",
            "Check the 'View Information' tab to see your accepted items."
        ]
        import random
        return Response({'tip': random.choice(tips)})