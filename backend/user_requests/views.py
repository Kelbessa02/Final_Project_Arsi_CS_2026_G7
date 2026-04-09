from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .models import UserRequest
from .serializers import UserRequestSerializer, RequestReplySerializer

class PendingRequestsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role == 'admin':
            pending = UserRequest.objects.filter(recipient_role='admin', status='pending')
        else:
            pending = UserRequest.objects.none()
        serializer = UserRequestSerializer(pending, many=True)
        return Response(serializer.data)

class RequestDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, request_id):
        if request.user.role != 'admin':
            return Response({'error': 'Not authorized'}, status=403)
        try:
            req = UserRequest.objects.get(id=request_id, recipient_role='admin')
        except UserRequest.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)
        serializer = UserRequestSerializer(req)
        return Response(serializer.data)

class ReplyToRequestView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, request_id):
        if request.user.role != 'admin':
            return Response({'error': 'Only admin can reply'}, status=403)
        try:
            req = UserRequest.objects.get(id=request_id, recipient_role='admin')
        except UserRequest.DoesNotExist:
            return Response({'error': 'Request not found'}, status=404)

        serializer = RequestReplySerializer(data=request.data)
        if serializer.is_valid():
            req.admin_reply = serializer.validated_data['admin_reply']
            if 'reply_attachment' in request.FILES:
                req.reply_attachment = request.FILES['reply_attachment']
            req.status = 'accepted'
            req.save()
            return Response({'message': 'Reply sent successfully'})
        return Response(serializer.errors, status=400)