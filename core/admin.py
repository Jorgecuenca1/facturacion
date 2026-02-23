from django.contrib import admin
from .models import ModuleRegistry, CompanyModule


@admin.register(ModuleRegistry)
class ModuleRegistryAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'category', 'monthly_price', 'is_free', 'is_base', 'sort_order', 'active']
    list_filter = ['category', 'is_free', 'is_base', 'active']
    list_editable = ['monthly_price', 'is_free', 'is_base', 'sort_order', 'active']
    search_fields = ['code', 'name']


@admin.register(CompanyModule)
class CompanyModuleAdmin(admin.ModelAdmin):
    list_display = ['business_profile', 'module', 'status', 'activated_at', 'expires_at']
    list_filter = ['status', 'module']
    search_fields = ['business_profile__business_name', 'module__name']
