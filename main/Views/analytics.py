from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseBadRequest
from Models.URL import URL, analtyics
from Models.urser import User
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Value
from django.db.models.functions import Coalesce

@login_required
def get_uer_analytics(request):
    user = User.objects.filter(username=request.user.username).first()
    
    # N+1 Optimization: fetch urls and annotate with the sum of all their clicks in one query!
    user_url_obj = URL.objects.filter(user_id=user).annotate(
        total_clicks_agg=Coalesce(Sum('analtyics__click_count'), Value(0))
    )
    
    data = {}
    data["url_count"] = user_url_obj.count()
    
    # Map the annotated aggregate to the click_count property expected by the template
    for i in user_url_obj:
        i.click_count = i.total_clicks_agg
        
    data["all_url"] = user_url_obj
    data["total_clicks"] = user.click_sum
    
    return render(request, "home.html", {"user": user, "data": data, "active_tab": "analytics"})

from django.conf import settings
redis_client = settings.REDIS_CLIENT

@login_required
def delete_url(request, short_key):
    user = User.objects.filter(username=request.user.username).first()
    url_obj = get_object_or_404(URL, short_key=short_key, user_id=user)
    
    # Invalidate Redis cache
    redis_client.hdel("urls", short_key)
    
    url_obj.delete()
    return redirect('home')

@login_required
def edit_url(request, short_key):
    user = User.objects.filter(username=request.user.username).first()
    url_obj = get_object_or_404(URL, short_key=short_key, user_id=user)
    
    if request.method == "POST":
        new_short_key = request.POST.get("new_short_key")
        if new_short_key and new_short_key != short_key:
            if URL.objects.filter(short_key=new_short_key).exists():
                analytics_data = analtyics.objects.filter(url_id=url_obj).order_by('-created_at')
                url_obj.click_count = analytics_data.aggregate(Sum('click_count'))['click_count__sum'] or 0
                return render(request, "url_details.html", {"url": url_obj, "analytics_data": analytics_data, "error": "Short key already exists!"})
            
            url_obj.short_key = new_short_key
            url_obj.save()
            
            # Update Redis cache
            redis_client.hdel("urls", short_key)
            redis_client.hset("urls", new_short_key, url_obj.root_url)
            
            return redirect('url_details', short_key=new_short_key)
            
    return redirect('url_details', short_key=short_key)

@login_required
def url_details(request, short_key):
    user = User.objects.filter(username=request.user.username).first()
    url_obj = get_object_or_404(URL, short_key=short_key, user_id=user)
    
    analytics_data = analtyics.objects.filter(url_id=url_obj).order_by('-created_at')
    url_obj.click_count = analytics_data.aggregate(Sum('click_count'))['click_count__sum'] or 0
    
    return render(request, "url_details.html", {
        "url": url_obj,
        "analytics_data": analytics_data,
        "host": request.get_host()
    })