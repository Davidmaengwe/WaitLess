
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.db import transaction
import math
from .models import Business, Service, QueueEntry
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .forms import (
    BusinessRegistrationForm,
    BusinessOwnerRegistrationForm,
    ServiceForm,
    QueueEntryForm,
    CustomerRegistrationForm
)


def home(request):
    return render(request, "core/index.html")


def browse_businesses(request):
    businesses = Business.objects.filter(is_active=True)

    return render(
        request,
        "core/browse_businesses.html",
        {
            "businesses": businesses
        }
    )


def business_details(request, business_id):
    business = get_object_or_404(
        Business,
        id=business_id,
        is_active=True
    )

    services = business.services.filter(is_active=True)

    return render(
        request,
        "core/business_details.html",
        {
            "business": business,
            "services": services
        }
    )


@login_required(login_url="owner_login")
def business_register(request):
    if request.method == "POST":
        form = BusinessRegistrationForm(request.POST, request.FILES)

        if form.is_valid():
            business = form.save(commit=False)
            business.owner = request.user
            business.save()

            return redirect("/register-business/?success=1")

    else:
        form = BusinessRegistrationForm()

    return render(
        request,
        "core/business_register.html",
        {
            "form": form,
            "success": request.GET.get("success") == "1"
        }
    )


@login_required(login_url="owner_login")
def edit_business(request, business_id):

    business = get_object_or_404(
        Business,
        id=business_id,
        owner=request.user
    )

    if request.method == "POST":

        form = BusinessRegistrationForm(
            request.POST,
            request.FILES,
            instance=business
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Business updated successfully!")
            return redirect("owner_dashboard")

    else:
        form = BusinessRegistrationForm(instance=business)

    return render(
        request,
        "core/edit_business.html",
        {
            "form": form,
            "business": business
        }
    )

@login_required(login_url="customer_login")
def customer_dashboard(request):
    if not hasattr(request.user, "customer_profile"):
        messages.error(request, "Please log in using a customer account.")
        return redirect("customer_login")
    active_ticket = request.user.customer_queue_entries.filter(
        status__in=["WAITING", "SERVING"]
    ).order_by("-created_at").first()
    customers_ahead = (
        max(active_ticket.get_position() - 1, 0)
        if active_ticket else 0
    )
    queue_history = request.user.customer_queue_entries.filter(
        status__in=["COMPLETED", "SKIPPED"]
    ).order_by("-created_at")

    return render(request, "core/customer_dashboard.html",{
        "active_ticket": active_ticket,
        "customers_ahead": customers_ahead,
        "queue_history": queue_history,
    })


def owner_register(request):
    if request.method == "POST":
        form = BusinessOwnerRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            return redirect("business_register")

    else:
        form = BusinessOwnerRegistrationForm()

    return render(
        request,
        "core/owner_register.html",
        {
            "form": form
        }
    )


def owner_login(request):
    if request.method == "POST":
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            if user.business.exists():
                return redirect("owner_dashboard")
            else:
                return redirect("business_register")

    else:
        form = AuthenticationForm()

    return render(
        request,
        "core/owner_login.html",
        {
            "form": form
        }
    )


@login_required(login_url="owner_login")
@require_POST
def owner_logout(request):
    logout(request)
    return redirect("home")


@login_required(login_url="owner_login")
def owner_dashboard(request):
    businesses = Business.objects.filter(
        owner=request.user
    )

    today = timezone.localdate()

    for business in businesses:
        today_queue = business.queue_entries.filter(
            created_at__date=today
        )

        business.waiting_count = today_queue.filter(
            status="WAITING"
        ).count()

        business.serving_count = today_queue.filter(
            status="SERVING"
        ).count()

        business.completed_count = today_queue.filter(
            status="COMPLETED"
        ).count()

        business.total_customers = today_queue.count()
        
    return render(
        request,
        "core/dashboard.html",
        {
            "businesses": businesses
        }
    )


@login_required(login_url="owner_login")
def add_service(request, business_id):
    business = get_object_or_404(
        Business,
        id=business_id,
        owner=request.user
    )

    if request.method == "POST":
        form = ServiceForm(request.POST)

        if form.is_valid():
            service = form.save(commit=False)
            service.business = business
            service.save()

            return redirect("owner_dashboard")

    else:
        form = ServiceForm()

    return render(
        request,
        "core/add_service.html",
        {
            "form": form,
            "business": business
        }
    )


@login_required(login_url="customer_login")
def join_queue(request, business_id, service_id):
    if not hasattr(request.user, "customer_profile"):
        messages.error(request, "Please use a customer account to join a queue.")
        return redirect("customer_login")
    customer_profile = request.user.customer_profile

    business = get_object_or_404(
        Business,
        id=business_id,
        is_active=True
    )

    service = get_object_or_404(
        Service,
        id=service_id,
        business=business,
        is_active=True
    )

    current_time = timezone.localtime().time()
    business_is_open = True

    if business.openning_time and business.closing_time:
        if business.openning_time < business.closing_time:
            business_is_open = (
                business.openning_time <= current_time < business.closing_time
            )
        else:
            business_is_open = (
                current_time >= business.openning_time
                or current_time < business.closing_time
            )

    if request.method == "POST" and business_is_open:
        form = QueueEntryForm(request.POST)

        if form.is_valid():
            existing_entry = QueueEntry.objects.filter(
                business=business,
                service=service,
                customer_phone=form.cleaned_data["customer_phone"],
                status__in=["WAITING", "SERVING"],
            ).first()

            if existing_entry:
                return render(
                    request,
                    "core/join_queue.html",
                    {
                        "form": form,
                        "business": business,
                        "service": service,
                        "business_is_open": business_is_open,
                        "error_message": "You have already joined this queue. Please use your existing tracking page."

                    }
                )

            queue_entry = form.save(commit=False)
            queue_entry.customer = request.user.username
            queue_entry.customer_phone = customer_profile.phone_number
            queue_entry.service = service

            with transaction.atomic():
                locked_business = Business.objects.select_for_update().get(
                    id=business.id
                )

                today = timezone.localdate()

                last_entry = locked_business.queue_entries.filter(
                    created_at__date=today
                ).order_by("-queue_number").first()

                queue_entry.business = locked_business
                queue_entry.queue_number = (
                    last_entry.queue_number + 1 if last_entry else 1
                )

                queue_entry.save()

            return redirect(
                "track_queue",
                tracking_token=queue_entry.tracking_token
            )

    else:
        form = QueueEntryForm()

    return render(
        request,
        "core/join_queue.html",
        {
            "form": form,
            "business": business,
            "service": service,
            "business_is_open": business_is_open,
        }
    )

def track_queue(request, tracking_token):
    queue_entry = get_object_or_404(
        QueueEntry,
        tracking_token=tracking_token
    )

    position = queue_entry.get_position()

    customers_ahead = max(position -1, 0)

    today = timezone.localdate()

    ahead_entries = QueueEntry.objects.filter(
        business=queue_entry.business,
        created_at__date=today,
        created_at__lt=queue_entry.created_at,
        status__in=["WAITING", "SERVING"]
    )

    estimated_wait = 0

    for entry in ahead_entries:
        duration = entry.service.duration_minutes

        if entry.status == "SERVING" and entry.started_at:
            elapsed = (
                timezone.now() - entry.started_at
            ).total_seconds() / 60

            remaining = max(duration - elapsed, 0)
            estimated_wait += remaining
        else:
            estimated_wait += duration

    estimated_wait = math.ceil(estimated_wait)

    return render(
        request,
        "core/track_queue.html",
        {
            "queue_entry": queue_entry,
            "customers_ahead": customers_ahead,
            "estimated_wait": estimated_wait
        }
    )


@login_required(login_url="owner_login")
def manage_queue(request, business_id):
    business = get_object_or_404(
        Business,
        id=business_id,
        owner=request.user
    )

    today = timezone.localdate()

    queue_entries = business.queue_entries.filter(
        created_at__date=today
    ).order_by("created_at")

    waiting_count = queue_entries.filter(status="WAITING").count()

    completed_count = queue_entries.filter(status="COMPLETED").count()

    serving_count = queue_entries.filter(status="SERVING").count()

    skipped_count = queue_entries.filter(status="SKIPPED").count()

    return render(
        request,
        "core/manage_queue.html",
        {
            "business": business,
            "queue_entries": queue_entries,
            "waiting_count": waiting_count,
            "completed_count": completed_count,
            "serving_count": serving_count,
            "skipped_count": skipped_count
        }
    )


@login_required(login_url="owner_login")
@require_POST
def call_next_customer(request, business_id):
    business = get_object_or_404(
        Business,
        id=business_id,
        owner=request.user
    )

    today = timezone.localdate()

    if business.queue_entries.filter(
        created_at__date=today,
        status="SERVING"
    ).exists():
        return redirect("manage_queue", business_id=business.id)

    currently_serving = business.queue_entries.filter(
        status="SERVING",
        created_at__date=today
    ).exists()

    if not currently_serving:
        next_customer = business.queue_entries.filter(
            status="WAITING",
            created_at__date=today
        ).order_by("created_at").first()

        if next_customer:
            next_customer.status = "SERVING"
            next_customer.started_at = timezone.now()
            next_customer.save()

    return redirect("manage_queue", business_id=business.id)


@login_required(login_url="owner_login")
@require_POST

def complete_customer(request, business_id, entry_id):
    business = get_object_or_404(
        Business,
        id=business_id,
        owner=request.user
    )

    queue_entry = get_object_or_404(
        QueueEntry,
        id=entry_id,
        status="SERVING",
        business_id=business_id
    )

    queue_entry.status = "COMPLETED"   
    queue_entry.started_at = None
    queue_entry.save()

    return redirect("manage_queue", business_id=business.id)
    


@login_required(login_url="owner_login")
@require_POST
def skip_customer(request, business_id, entry_id):
    business = get_object_or_404(
        Business,
        id=business_id,
        owner=request.user
    )

    queue_entry = get_object_or_404(
        QueueEntry,
        id=entry_id,
        business=business,
    )

    
    if queue_entry.status not in  ["WAITING", "SERVING"]:
        return redirect("manage_queue", business_id=business.id)
    
    queue_entry.status = "SKIPPED"
    queue_entry.started_at = None
    queue_entry.save()

    return redirect("manage_queue", business_id=business.id)


def customer_register(request):
    if request.method == "POST":
        form = CustomerRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("customer_dashboard")

    else:
        form = CustomerRegistrationForm()

    return render(request, "core/customer_register.html", {
        "form": form
    })
def customer_login(request):
    if request.method =="POST":
        username = request.POST.get("username")
        phone_number = request.POST.get("phone_number")
        user = authenticate(
            request,
            username=username,
            password=phone_number
        )
        if user is not None:
            if hasattr(user,"customer_profile"):
                login(request, user)
                return redirect("customer_dashboard")
            messages.error(request, "This account is not a customer account.")
        else:
            messages.error(request, "Invalid username or phone number.")
    return render(request, "core/customer_login.html")
    