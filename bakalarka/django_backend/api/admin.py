from django.contrib import admin
from .models import Destilat, InventorySession, InventoryItem

admin.site.register(Destilat)
admin.site.register(InventorySession)
admin.site.register(InventoryItem)
