from django.shortcuts import render
from Models.URL import URL ,analtyics
from django.http import HttpResponseBadRequest
from django.shortcuts import redirect
from django.utils import timezone
import hashlib
import random
from django.conf import settings
from django.db.models import F

redis_client = settings.REDIS_CLIENT


def generate_short_key(long_url, user=None):
    # If user is provided, check if THEY already have this URL shortened
    if user:
        existing = URL.objects.filter(root_url=long_url, user_id=user).first()
        if existing:
            return existing.short_key
            
    # Otherwise, generate a new hash. We add a random salt if it's for a specific user 
    # to ensure they get a unique key even if the URL is already in the system.
    salt = str(random.random()) if user else ""
    url_hash = hashlib.md5((long_url + salt).encode()).hexdigest()[:7]
    
    chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    while URL.objects.filter(short_key=url_hash).exists(): 
        url_hash = url_hash + random.choice(chars)
    return url_hash

def shorten(request):
    if request.method == "POST":
        long_url = request.POST.get("long_url")
        if not long_url:
            return redirect("home")

        user_instance = request.user if request.user.is_authenticated else None
        
        # Check if this user (or anonymous) already has this URL
        url_obj = URL.objects.filter(root_url=long_url, user_id=user_instance).first()
        
        if not url_obj:
            short_key = generate_short_key(long_url, user=user_instance)
            url_obj = URL.objects.create(root_url=long_url, short_key=short_key, user_id=user_instance)
        
        short_key = url_obj.short_key
        short_url = request.build_absolute_uri('/') + short_key
        
        # Cache in Redis
        redis_client.hset("urls", short_key, long_url)
        
        # If logged in, we need to show the dashboard with the new link
        if request.user.is_authenticated:
            from main.Views.analytics import get_uer_analytics
            # We call the analytics view directly but pass the short_url in context
            # This is a bit of a hack, better to use messages or a shared helper
            response = get_uer_analytics(request)
            if hasattr(response, 'context_data'):
                response.context_data['short_url'] = short_url
            else:
                # If it's a standard TemplateResponse, we can add to context
                if hasattr(response, 'context'):
                    response.context['short_url'] = short_url
            return response

        return render(request, "home.html", {"short_url": short_url})
    return redirect("home")

def get_url(request, short_key):
    # 1. Fast path: Get root_url from Redis
    root_url = redis_client.hget("urls", short_key)
    
    # 2. Fetch URL object (Required for analytics)
    url_obj = URL.objects.filter(short_key=short_key).first()
    
    if not url_obj:
        print(f"[ERROR] URL not found for key: {short_key}")
        return HttpResponseBadRequest("URL not found", status=404)
        
    if not root_url:
        root_url = url_obj.root_url
        redis_client.hset("urls", short_key, root_url)

    print(f"[LOG] Processing click for {short_key} -> {root_url}")

    # 3. Update Analytics (Daily Granularity)
    today = timezone.now().date()
    try:
        # Use filter and update to avoid race conditions and MultipleObjectsReturned
        updated = analtyics.objects.filter(url_id=url_obj, created_at__date=today).update(click_count=F('click_count') + 1)
        
        if not updated:
            # If no record exists for today, create one
            analtyics.objects.create(url_id=url_obj, click_count=1)
            print(f"[LOG] Created new analytics record for today")
        else:
            print(f"[LOG] Incremented existing analytics record")
            
        # 4. Update User Global Stats
        if url_obj.user_id:
            user_instance = url_obj.user_id
            user_instance.click_sum = F('click_sum') + 1
            user_instance.save(update_fields=['click_sum'])
            print(f"[LOG] Updated user click_sum for {user_instance.username}")

    except Exception as e:
        print(f"[ERROR] Analytics update failed: {str(e)}")
            
    return redirect(root_url)
