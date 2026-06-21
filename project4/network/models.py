from django.contrib.auth.models import AbstractUser
from django.db import models


def user_directory_path(instance, filename):
    return f'posts/user_{instance.author.id}/{filename}'

def user_avatars_directory_path(instance, filename):
    return f'avatars/user_{instance.user.id}/{filename}'


class User(AbstractUser):
    pass

class Follow(models.Model):
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name="following")
    followed = models.ForeignKey(User, on_delete=models.CASCADE, related_name="followers")

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    avatar = models.ImageField(upload_to=user_avatars_directory_path, blank=True, null=True)
    bio = models.TextField(max_length=1000, blank=True)

class Post(models.Model):
   author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posts")
   content = models.TextField(blank=True, null=True)
   timestamp = models.DateTimeField(auto_now_add=True)
   img = models.ImageField(upload_to=user_directory_path, blank=True, null=True)
   likes = models.ManyToManyField(User, blank=True, related_name="liked_posts")

class Comment(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    content = models.TextField(blank=True, null=True)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")

