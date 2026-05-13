import os
import django
from django.db.models import Sum

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "url_shortner.settings")
django.setup()

from Models.urser import User
from Models.URL import URL, analtyics

for user in User.objects.all():
    urls = URL.objects.filter(user_id=user)
    total = analtyics.objects.filter(url_id__in=urls).aggregate(Sum('click_count'))['click_count__sum'] or 0
    user.click_sum = total
    user.save(update_fields=['click_sum'])
    print(f"Updated user {user.username} with click_sum {total}")
