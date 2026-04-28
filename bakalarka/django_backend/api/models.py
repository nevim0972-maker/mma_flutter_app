from django.db import models

class Destilat(models.Model):
    # 'name' jako primární klíč, jak jsi to měl původně
    name = models.CharField(max_length=255, primary_key=True)
    ean = models.CharField(max_length=13, db_index=True)
    max_volume = models.DecimalField(max_digits=10, decimal_places=1)  # [l]
    weight_empty = models.DecimalField(max_digits=10, decimal_places=3) # [g]
    weight_full = models.DecimalField(max_digits=10, decimal_places=3)  # [g]
    image = models.CharField(max_length=500, null=True, blank=True)

    def __str__(self):
        return self.name

class InventorySession(models.Model):
    """Nahrazuje tvé dynamické vytváření tabulek. 
    Každá nová inventura bude jeden záznam zde."""
    created_at = models.DateTimeField(auto_now_add=True)
    description = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"Inventura {self.created_at.strftime('%Y-%m-%d %H:%M:%S')}"

class InventoryItem(models.Model):
    """Položky konkrétní inventury."""
    session = models.ForeignKey(InventorySession, on_delete=models.CASCADE, related_name='items')
    # Propojíme položku přímo s číselníkem destilátů
    destilat = models.ForeignKey(Destilat, on_delete=models.PROTECT)
    volume = models.IntegerField() # [ml]

    def __str__(self):
        return f"{self.destilat.name} - {self.volume}ml"
