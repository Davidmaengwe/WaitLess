
from django.contrib import admin
from .models import Business, Service, QueueEntry


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'business_type',
        'location',
        'phone_number',
        'is_active',
    )

    search_fields = ('name', 'location')

    list_filter = (
        'business_type',
        'is_active',
    )


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'business',
        'price',
        'duration_minutes',
        'is_active',
    )

    search_fields = ('name', 'business__name')

    list_filter = (
        'is_active',
    )

    admin.site.register(QueueEntry)
