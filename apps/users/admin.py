from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ('email',)
    list_display = ('email', 'first_name', 'last_name', 'role', 'total_points', 'is_active')
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Shaxsiy', {'fields': ('first_name', 'last_name', 'phone', 'birth_date', 'avatar', 'region', 'district')}),
        ('Ruxsatlar', {'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Ballar', {'fields': ('total_points',)}),
        ('Sana', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {'classes': ('wide',), 'fields': ('email', 'password1', 'password2', 'is_staff', 'is_active')}),
    )
    search_fields = ('email', 'first_name', 'last_name', 'phone')
