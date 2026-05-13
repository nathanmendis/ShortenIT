from django.urls import path
from main.Views import auth, shorten_url, analytics,user_views

urlpatterns = [
    path("signup", auth.Signup, name="signup"),
    path("login", auth.login, name="login"),
    path("logout", auth.logout_user, name="logout"),
    path("", auth.home, name="home"),
    path("shorten", shorten_url.shorten, name="shorten"),
    path("analytics", analytics.get_uer_analytics, name="get_uer_analytics"),
    path("edit_profile", user_views.edit_profile, name="edit_profile"),
    path("manage/<str:short_key>/", analytics.url_details, name="url_details"),
    path("manage/<str:short_key>/edit", analytics.edit_url, name="edit_url"),
    path("manage/<str:short_key>/delete", analytics.delete_url, name="delete_url"),
    path("<str:short_key>", shorten_url.get_url, name="get_url"),
]
