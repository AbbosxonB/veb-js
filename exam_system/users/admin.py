from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Group, Subject, SubjectGroup


class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'group', 'is_active')
    list_filter = ('role', 'is_active', 'group')
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('role', 'group')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Additional Info', {'fields': ('role', 'group')}),
    )


admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Group)
admin.site.register(Subject)
admin.site.register(SubjectGroup)