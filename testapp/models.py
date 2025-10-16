from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator

class CalculatorState(models.Model):
    result = models.FloatField(default=0.0)

    def __str__(self):
        return f"Current Result: {self.result}"