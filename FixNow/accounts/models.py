from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError

class CustomUser(AbstractUser):
    
    email = models.EmailField(unique=True)

    class Role(models.TextChoices):
        STUDENT = 'STUDENT', 'Student'
        ADMIN_1 = 'ADMIN_1', 'Admin 1'
        ADMIN_2 = 'ADMIN_2', 'Admin 2'

    class Specialty(models.TextChoices):
        ELECTRICIAN = 'ELECTRICIAN', 'Electrician'
        CARPENTER = 'CARPENTER', 'Carpenter'
        PLUMBER = 'PLUMBER', 'Plumber'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.STUDENT
    )

    specialty = models.CharField(
        max_length=20,
        choices=Specialty.choices,
        blank=True,
        default='',
    )

    phone = models.CharField(
        max_length=20,
        blank=True,
        default='',
    )

    def __str__(self):
        return f"{self.username} - {self.role}"
    
    def clean(self):
        super().clean()
        if self.role == self.Role.ADMIN_2:
            if not self.specialty:
                raise ValidationError({
                'specialty': 'Admin 2 must have a specialty.'
            })
        else:
            if self.specialty:
                raise ValidationError({
                'specialty': 'Only Admin 2 can have a specialty.'
            })
                
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
