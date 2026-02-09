from django.db import models

class Account(models.Model):
    acc_no = models.BigIntegerField(primary_key=True)
    name = models.CharField(max_length=32)
    mobile = models.BigIntegerField(unique=True)
    aadhar = models.BigIntegerField(unique=True)
    address = models.CharField(max_length=256)
    dob = models.DateField()
    gender = models.CharField(max_length=10)
    occupation = models.CharField(max_length=50)
    pin = models.CharField(max_length=200, default="0")
    balance = models.FloatField(default=1000)

    def __str__(self):
        return self.name
