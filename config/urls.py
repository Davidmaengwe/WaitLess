"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from core import  views
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),
    path("", views.home, name='home'),

    path(
        "businesses/",
        views.browse_businesses,
        name="browse_businesses"
    ),

    path(
        "business/<int:business_id>/",
        views.business_details,
        name="business_details"
    ),

    path(
        "register-business/",
        views.business_register,
        name="business_register"
    ),
    path(
        "dashboard/",
        views.owner_dashboard,
        name="owner_dashboard"
    ),
    path(
        "register-owner/",
        views.owner_register,
        name="owner_register"
    ),
    path(
        "login/",
        views.owner_login,
        name="owner_login"
    ),
    path(
        "logout/",
        views.owner_logout,
        name="owner_logout"
    ),
    path(
        "dashboard/business/<int:business_id>/add-service/",
        views.add_service,
        name="add_service"
    ),
    path(
        "business/<int:business_id>/service/<int:service_id>/join/",
        views.join_queue,
        name="join_queue"
    ),
    path(
        "business/<int:business_id>/queue/",
        views.manage_queue,
        name="manage_queue"
    ),
    path(
        "business/<int:business_id>/queue/call-next/",
        views.call_next_customer,
        name="call_next_customer"
    ),
    path(
        "business/<int:business_id>/queue/<int:entry_id>/complete/",
        views.complete_customer,
        name="complete_customer"
    ),
    path(
        "business/<int:business_id>/queue/<int:entry_id>/skip/",
        views.skip_customer,
        name="skip_customer"
    ),
    path(
        "track/<uuid:tracking_token>/",
        views.track_queue,
        name="track_queue"
    ),
    path(
        "business/<int:business_id>/edit/",
        views.edit_business,
        name="edit_business"
    ),
    path(
        "customer/register/",
        views.customer_register,
        name="customer_register"
    ),
    path(
        "customer/login/",
        views.customer_login,
        name="customer_login"
    ),
    path(
        "customer/dashboard/",
        views.customer_dashboard,
        name="customer_dashboard"
    ),
    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root= settings.MEDIA_ROOT)