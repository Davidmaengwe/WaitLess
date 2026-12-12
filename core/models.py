
from django.db import models
from django.conf import settings
import uuid
from django.utils import timezone
from django.core.exceptions import ValidationError


class Business(models.Model):

    BUSINESS_TYPES = [
        ("BARBERSHOP", "Barbershop"),
        ("SALON", "Salon"),
    ]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="business",
        null=True,
        blank=True
    )

    name = models.CharField(max_length=150)

    business_type = models.CharField(
        max_length=20,
        choices=BUSINESS_TYPES
    )

    description = models.TextField(blank=True)
    image = models.ImageField(
        upload_to="business_images/",
        blank=True,
        null=True
    )
    location = models.CharField(max_length=225)
    openning_time = models.TimeField(null=True, blank=True)
    closing_time = models.TimeField(null=True, blank=True)
    phone_number = models.CharField(max_length=20)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name




class Service(models.Model):

    business = models.ForeignKey(
        Business,
        on_delete=models.CASCADE,
        related_name="services"
    )

    name = models.CharField(
        max_length=100,
        default="Existing Service"
    )

    description = models.TextField(blank=True)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    duration_minutes = models.PositiveIntegerField(default=30)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()

        if self.price is not None and self.price < 0:
            raise ValidationError("Price cannot be negative.")

        if self.duration_minutes is not None and self.duration_minutes <= 0:
            raise ValidationError("Service duration must be greater than zero,")

class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(price__gte=0),
                name="service_duration_nonnegative"
            ),
            models.CheckConstraint(
                condition=models.Q(duration_minutes_gt=0),
                name="service_duration_positive"
            ),
        ]



class QueueEntry(models.Model):

    STATUS_CHOICES = [
        ("WAITING", "Waiting"),
        ("SERVING", "Serving"),
        ("COMPLETED", "Completed"),
        ("SKIPPED", "Skipped"),
    ]

    business = models.ForeignKey(
        Business,
        on_delete=models.CASCADE,
        related_name="queue_entries"
    )

    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name="queue_entries"
    )

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="customer_queue_entries"
    )

    customer_name = models.CharField(max_length=150)
    customer_phone = models.CharField(max_length=20)
    queue_number = models.PositiveIntegerField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="WAITING"
    )

    started_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    tracking_token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    def __str__(self):
        return f"{self.customer_name} - Queue {self.queue_number}"

    def get_position(self):

        if self.status not in ["WAITING", "SERVING"]:
            return 0

        today = timezone.localdate()

        customers_ahead = QueueEntry.objects.filter(
            business=self.business,
            status__in=["WAITING", "SERVING"],
            created_at__date=today,
            created_at__lt=self.created_at
        ).count()
        return customers_ahead + 1

    def clean(self):
        super().clean()

        if self.business_id and self.service_id:
            if self.service.business_id != self.business_id:
                raise ValidationError({
                    "service": "This service does not belong to the selected business."
                })
class CustomerProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="customer_profile"
    )
    phone_number = models.CharField(
        max_length=20,
        unique=True
    )

    def __str__(self):
        return self.user.username