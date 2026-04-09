from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator

# ========== CUSTOM USER MODEL ==========
class User(AbstractUser):
    """Custom User model to handle auto-generated UserID and role"""
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('manager', 'Manager'),
        ('user', 'User'),
    )
    GENDER_CHOICES = (
        ('M', 'Male'),
        ('F', 'Female'),
    )
    OFFICER_LEVEL = (
        ('commissioner', 'Commissioner'),
        ('inspector', 'Inspector'),
        ('commander', 'Commander'),
        ('sajin', 'Sajin'),
    )
    
    full_name = models.CharField(max_length=100, blank=True, null=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')
    phone = models.CharField(
        max_length=15,
        validators=[RegexValidator(r'^\+251\d{9}$', message="Phone must start with +251 and have 9 digits after")],
        blank=True,
        null=True
    )
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, null=True)
    officer_level = models.CharField(max_length=20, choices=OFFICER_LEVEL, blank=True, null=True)
    bio = models.TextField(blank=True, max_length=150)
    education = models.TextField(blank=True)
    work_experience = models.TextField(blank=True)

    def save(self, *args, **kwargs):
        if not self.username:
            prefix = 'A' if self.role == 'admin' else ('M' if self.role == 'manager' else 'U')
            last_user = User.objects.filter(role=self.role).order_by('-id').first()
            last_num = 0
            if last_user and last_user.username:
                import re
                match = re.search(r'\d+', last_user.username)
                if match:
                    last_num = int(match.group())
            new_num = last_num + 1
            self.username = f"{prefix}{new_num:04d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


# ========== USER EQUIPMENT ==========
class UserEquipment(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='equipment')
    communication_device = models.CharField(max_length=10, default='inactive')
    transportation_tool = models.CharField(max_length=10, default='inactive')
    personal_protective_equipment = models.CharField(max_length=10, default='inactive')
    weapon = models.CharField(max_length=10, default='inactive')

    def __str__(self):
        return f"{self.user.username} equipment"


# ========== MATERIALS AND ASSIGNMENTS ==========
class BaseMaterial(models.Model):
    name = models.CharField(max_length=100)
    serial_number = models.CharField(max_length=50, unique=True)
    model = models.CharField(max_length=50)
    status = models.CharField(max_length=10, default='inactive')
    date_added = models.DateField(auto_now_add=True)
    # No assigned_to field here

    class Meta:
        abstract = True

class CommunicationDevice(BaseMaterial):
    pass

class Weapon(BaseMaterial):
    pass

class TransportationTool(BaseMaterial):
    pass

class PersonalProtectiveEquipment(BaseMaterial):
    pass

class Assignment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='assignments')
    material_type = models.CharField(max_length=30)  # e.g., 'communication_device', 'weapon'
    material_id = models.PositiveIntegerField()
    assigned_date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=20, default='pending')

    def get_material(self):
        mapping = {
            'communication_device': CommunicationDevice,
            'weapon': Weapon,
            'transportation_tool': TransportationTool,
            'personal_protective_equipment': PersonalProtectiveEquipment,
        }
        return mapping[self.material_type].objects.get(id=self.material_id)