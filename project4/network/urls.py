
from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index_default"),
    path("index/<int:page_num>", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("create", views.create_post, name="create"),
    path("profile/<int:user_id>/<int:page_num>", views.profile_view, name="profile"),
    path("toggle_follow/<int:user_id>", views.toggle_follow, name="toggle_follow"),
    path("profile-settings", views.edit_profile, name="edit_profile"),
    path("following/<int:page_num>", views.following_view, name="following"),
    path("edit_post/<int:post_id>", views.edit_post, name="edit_post"),
    path("handle_likes/<int:post_id>", views.handle_likes, name="handle_likes"),
    path("handle_comments/<int:post_id>", views.handle_comments, name="handle_comments"),
    path("delete_post<int:post_id>", views.delete_post, name="delete_post")
]
