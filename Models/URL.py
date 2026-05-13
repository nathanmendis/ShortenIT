from django.db import models
from Models.urser import User

class URL(models.Model):
    user_id=models.ForeignKey(User,on_delete=models.CASCADE,null=True)
    url_id=models.AutoField(primary_key=True)
    root_url = models.CharField(max_length=255)
    short_key=models.CharField(max_length=50)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

class analtyics(models.Model):
    url_id=models.ForeignKey(URL,on_delete=models.CASCADE)
    click_count=models.IntegerField(default=0)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
