from django import forms
from .models import Business, Service, QueueEntry
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import CustomerProfile 



class BusinessOwnerRegistrationForm(UserCreationForm):

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            "placeholder": "Enter your email address"
        })
    )

    class Meta:
        model = User

        fields = [
            "username",
            "email",
            "password1",
            "password2",
        ]

        widgets = {
            "username": forms.TextInput(attrs={
                "placeholder": "Choose a username"
            }),
        }

    def clean(self):
        cleaned_data = super().clean()

        opening = cleaned_data.get("opening_time")
        closing = cleaned_data.get("closing_time")

        if bool(opening) != bool(closing):
            raise forms.ValidationError(
                "Please provide both opening and clossing times."
            )
        return cleaned_data


class BusinessRegistrationForm(forms.ModelForm):


    opening_time = forms.TimeField(
                widget=forms.TimeInput(attrs={"type": "time"})
            )
    
    closing_time = forms.TimeField(
                widget=forms.TimeInput(attrs={"type": "time"})
            )

    class Meta:
        model = Business

        fields = [
            "name",
            "business_type",
            "description",
            "image",
            "location",
            "phone_number",
            "opening_time",
            "closing_time",
        ]
        

        widgets = {
            "name": forms.TextInput(attrs={
                "placeholder": "Enter your business name"
            }),
            "business_type": forms.Select(),
            "description": forms.Textarea(attrs={
                "placeholder": "Tell customers about your business",
                "rows": 4
            }),
            "image": forms.FileInput(attrs={
                "accept": "image/*"
            }),
            "location": forms.TextInput(attrs={
                "placeholder": "Enter your business location"
            }),
            "phone_number": forms.TextInput(attrs={
                "placeholder": "Enter your business phone number"
            }),
        }

class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service

        fields = [
            "name",
            "description",
            "price",
            "duration_minutes",
        ]

        widgets = {
            "name": forms.TextInput(attrs={
                "placeholder": "Enter service name"
            }),

            "description": forms.TextInput(attrs={
                "placeholder": "Describe the service",
                "rows": 3
            }),

            "price": forms.NumberInput(attrs={
                "placeholder": "Enter service price"
            }),
            "duration_minutes": forms.NumberInput(attrs={
                "placeholders": "Estimated duration in minutes"
            }),
        }


class QueueEntryForm(forms.ModelForm):
    class Meta:
        model = QueueEntry

        fields = [
            "customer_name",
            "customer_phone",
        ]

        widgets = {
            "cutomer_name": forms.TextInput(attrs={
                "placeholder": "Enter your full name" 
            }),

            "cutomer_phone": forms.TextInput(attrs={
                "placeholder": "Enter your phone number"
            }),
        }

class CustomerRegistrationForm(forms.ModelForm):
    phone_number = forms.CharField(max_length=20)

    class Meta:
        model = User
        fields = ["username"]
    def save(self, commit = True):
        user = super().save(commit=False)
        phone = self.cleaned_data["phone_number"]
        user.set_password(phone)

        if commit:
            user.save()
            CustomerProfile.objects.create(
                user=user,
                phone_number=phone
            )
        return user


