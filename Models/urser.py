from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    user_id=models.AutoField(primary_key=True)
    email=models.EmailField(unique=True)
    username=models.CharField(max_length=100, unique=True)
    password=models.CharField(max_length=100)
    click_sum=models.IntegerField(default=0)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
