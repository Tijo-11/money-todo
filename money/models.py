from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Asset(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name

class Liability(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name

class Transaction(models.Model):
    TYPE_CHOICES = (
        ('credit', 'Credit'),
        ('debit', 'Debit'),
    )
    CATEGORY_CHOICES = (
        ('expense', 'Expense'),
        ('asset', 'Asset'),
        ('liability', 'Liability'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES, blank=True, null=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.TextField(blank=True)
    date = models.DateField(default=timezone.now)
    asset = models.ForeignKey(Asset, on_delete=models.SET_NULL, null=True, blank=True)
    liability = models.ForeignKey(Liability, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return f"{self.type} - {self.amount}"
    
    def save(self, *args, **kwargs):
        if self.type == 'debit':
            if self.category == 'asset' and self.asset:
                self.asset.value += self.amount
                self.asset.save()
            elif self.category == 'liability' and self.liability:
                self.liability.value -= self.amount
                self.liability.save()
        super().save(*args, **kwargs)