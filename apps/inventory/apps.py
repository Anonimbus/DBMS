from django.apps import AppConfig


class InventoryConfig(AppConfig):
    # auto-incrementing p.k. field (64-bit integer)
    default_auto_field = 'django.db.models.BigAutoField' 
    
    name = 'apps.inventory'  # ← must match INSTALLED_APPS
