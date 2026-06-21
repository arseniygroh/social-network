from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.core.paginator import Paginator
import json
from django.http import JsonResponse

from .models import User, Post, Profile, Follow, Comment

def create_paginator(posts):
    p = Paginator(posts, 10)
    return p


def index(request, page_num=1):
    posts = Post.objects.all().order_by('-timestamp')
    p = create_paginator(posts)
    page = p.get_page(page_num)
    return render(request, "network/index.html", {
        "page": page
    })


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            Profile.objects.get_or_create(user=user)
            login(request, user)
            return HttpResponseRedirect(reverse("index", args=[1]))
        else:
            return render(request, "network/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "network/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index", args=[1]))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
            user_profile = Profile.objects.create(user=user)
            user_profile.save()
        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index", args=[1]))
    else:
        return render(request, "network/register.html")

def create_post(request):
    if request.method == "POST":
        content = request.POST["content"]
        img = request.FILES.get("img")
        post = Post.objects.create(author=request.user, content=content, img=img)
        post.save()
        return HttpResponseRedirect(reverse("index", args=[1]))
    else:
        return render(request, "network/create.html")

def profile_view(request, user_id, page_num):
    target_user = User.objects.get(id=user_id)
    profile = target_user.profile

    posts = target_user.posts.all().order_by('-timestamp')
    followers_count = target_user.followers.count()
    following_count = target_user.following.count()
    p = create_paginator(posts)
    page = p.get_page(page_num)
    is_following = False
    if request.user.is_authenticated:
        if Follow.objects.filter(follower=request.user, followed=target_user).exists():
            is_following = True

    return render(request, "network/profile.html", {
        "target_user": target_user,
        "profile": profile,
        "page": page,
        "followers_count": followers_count,
        "following_count": following_count,
        "is_following": is_following
    })

def toggle_follow(request, user_id):
    if request.method == "POST":
        target_user = User.objects.get(id=user_id)
        if Follow.objects.filter(follower=request.user, followed=target_user).exists():
            Follow.objects.filter(follower=request.user, followed=target_user).delete()
        else:
            Follow.objects.create(follower=request.user, followed=target_user)
        return HttpResponseRedirect(reverse("profile", args=[request.user.id, 1]))
    
    return HttpResponseRedirect(reverse("index", args=[1]))

def edit_profile(request):
    if request.method == "POST":
        bio = request.POST["bio"]
        avatar = request.FILES.get("avatar")
        profile = request.user.profile

        if bio is not None:
            profile.bio = bio
    
        if avatar:
            profile.avatar = avatar
        
        profile.save()
        
        return HttpResponseRedirect(reverse("profile", args=[request.user.id, 1]))

    return render(request, "network/profile-settings.html")   

def following_view(request, page_num):
    posts = Post.objects.filter(author__followers__follower=request.user).distinct().order_by('-timestamp')
    p = create_paginator(posts)
    page = p.get_page(page_num)
    return render(request, 'network/following.html', {'page': page})

def edit_post(request, post_id):
    if request.method == "PUT":
        data = json.loads(request.body)
        new_content = data.get("content")
        post = Post.objects.get(id=post_id)

        if post.author != request.user:
            return JsonResponse({"e": "You can only edit your own posts"}, status=403)
        
        post.content = new_content
        post.save()
        return JsonResponse({"message": "Post updated successfully"}, status=204)
    
    return JsonResponse({"e": "PUT request required"}, status=400)

def handle_likes(request, post_id):
    if request.method == "POST":
        post = Post.objects.get(id=post_id)

        if request.user in post.likes.all():
            post.likes.remove(request.user)
            liked = False
        else:
            post.likes.add(request.user)
            liked = True
        return JsonResponse({
            "likes_count": post.likes.count(),
            "liked": liked
        }, status=200)

    return JsonResponse({"e": "POST request required"}, status=400)

def handle_comments(request, post_id):
    if request.method == "POST":
        comment = request.POST["comment"]
        post = Post.objects.get(id=post_id)

        if comment is not None and comment.strip() != "":
            Comment.objects.create(
                author=request.user,
                post=post,
                content=comment
            )

        return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))

def delete_post(request, post_id):
    if request.method == "POST":
        post =  Post.objects.get(id=post_id)

        if post is not None and request.user == post.author:
            post.delete()

        return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))