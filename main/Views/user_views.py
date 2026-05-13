from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.http import HttpResponseBadRequest
from Models.urser import User
from Models.URL import URL

@login_required
def edit_profile(request):
    user = User.objects.filter(username=request.user.username).first()
    if request.method == "POST":
        new_email = request.POST.get("email")
        new_username = request.POST.get("username")
        
        if new_email and new_email != user.email:
            if User.objects.filter(email=new_email).exists():
                return render(request, "home.html", {"user": user, "active_tab": "edit_profile", "error": "Email already exists"})
            user.email = new_email
            
        if new_username and new_username != user.username:
            if User.objects.filter(username=new_username).exists():
                return render(request, "home.html", {"user": user, "active_tab": "edit_profile", "error": "Username already exists"})
            user.username = new_username
            
        user.save()
        return redirect("get_uer_analytics")
    
    return render(request, "home.html", {"user": user, "active_tab": "edit_profile"})