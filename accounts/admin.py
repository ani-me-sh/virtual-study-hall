from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'email_verified', 'timezone', 'is_staff', 'date_joined']
    list_filter = BaseUserAdmin.list_filter + ('email_verified',)
    fieldsets = BaseUserAdmin.fieldsets + (
        ('StudyHall', {'fields': ['timezone', 'email_verified']}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (None, {'fields': ['email']}),
    )
