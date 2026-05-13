from django.shortcuts import render, redirect
from django.http import HttpResponseBadRequest
from Models.urser import User
from Models.URL import URL
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login as auth_login

# Create your views here.
def Signup(request):
    if request.user.is_authenticated:
        return redirect("get_uer_analytics")
        
    if request.method=="POST":
        email=request.POST.get("email")
        username=request.POST.get("username")
        password=request.POST.get("password")
        password_confirmation=request.POST.get("password_confirmation")
        if password!=password_confirmation:
            return render(request, "signup.html", {"error": "Password and confirmation password do not match."})
        elif username=="" or email=="" or password=="":
            return render(request, "signup.html", {"error": "Please fill all the fields."})
        elif User.objects.filter(username=username).exists():
            return render(request, "signup.html", {"error": "Username already exists."})
        elif User.objects.filter(email=email).exists():
            return render(request, "signup.html", {"error": "Email already exists."})
        else:
            user=User(email=email,username=username)
            user.set_password(password) # Securely hash the password
            user.save()
            auth_login(request, user) # Automatically log the user in
            return redirect("get_uer_analytics")
    return render(request,"signup.html")

from django.db.models import Q

def login(request):
    if request.user.is_authenticated:
        return redirect("get_uer_analytics")
        
    if request.method=="POST":
        login_id=request.POST.get("login_id")
        password=request.POST.get("password")
        user=User.objects.filter(Q(email=login_id) | Q(username=login_id)).first()
        if user and user.check_password(password):
            auth_login(request, user) # Sets the session cookie
            return redirect("get_uer_analytics")
        else:
            return render(request, "login.html", {"error": "Invalid email/username or password."})
    return render(request,"login.html")

def home(request):
    if request.user.is_authenticated:
        return redirect("get_uer_analytics")
    return render(request,"home.html")

def logout_user(request):
    from django.contrib.auth import logout as auth_logout
    auth_logout(request)
    return redirect("home")
