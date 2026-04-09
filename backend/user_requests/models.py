from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class UserRequest(models.Model):
    REQUEST_TYPES = (
        ('comment', 'Comment'),
        ('password_reset', 'Password Reset'),
    )
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    )
    RECIPIENT_CHOICES = (
        ('admin', 'Admin'),
        ('manager', 'Manager'),
    )
    
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_requests')
    recipient_role = models.CharField(max_length=10, choices=RECIPIENT_CHOICES)
    request_type = models.CharField(max_length=20, choices=REQUEST_TYPES, default='comment')
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    attachment = models.FileField(upload_to='request_attachments/', blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    admin_reply = models.TextField(blank=True)
    reply_attachment = models.FileField(upload_to='reply_attachments/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.sender.username} to {self.recipient_role}: {self.subject[:30]}"