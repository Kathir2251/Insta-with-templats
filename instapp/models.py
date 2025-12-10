from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.text import slugify
import uuid
from django.utils import timezone


class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        abstract = True

class Profile(AbstractUser,BaseModel):
    slug = models.SlugField(unique=True , blank=True)
    is_admin = models.BooleanField(default= False)

    def __str__(self):
        return self.username
    
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.username)
            slug_candidate = base_slug
            counter = 1
            while Profile.objects.filter(slug = slug_candidate).exists():
                slug_candidate = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug_candidate
        super().save(*args,**kwargs)

class Post(BaseModel):
    CATEGORY_CHOICES = [
        ('education','Education'),
        ('sports','Sports'),
        ('travel','Travel'),
        ('food','Food'),
        ('other','Other')]
    slug = models.SlugField(unique=True, blank= True)
    author = models.ForeignKey(Profile, on_delete=models.CASCADE,related_name='posts')
    name = models.TextField()
    category = models.CharField(max_length=100,choices= CATEGORY_CHOICES)
    image = models.ImageField(upload_to="posts/")

    def __str__(self):
        return f"{self.name} by {self.author.username}"
    
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug_candidate = base_slug
            counter = 1
            while Post.objects.filter(slug= slug_candidate).exists():
                slug_candidate = f"{base_slug}-{counter}"
                counter+=1
            self.slug= slug_candidate
        super().save(*args ,**kwargs)

class Report(BaseModel):
    STATUS_CHOICES = [
        ("pending","Pending"),
        ("reviewed","Reviewed"),
        ("removed","Removed"),
        ("not_reported","Not_Reported")
    ]   
    slug = models.SlugField(unique=True, blank= True)
    reason = models.TextField()
    post = models.ForeignKey(Post, on_delete= models.CASCADE, related_name='reports')
    reported_by = models.ForeignKey(Profile, on_delete= models.CASCADE,related_name= 'reports')
    status = models.CharField(max_length=40,choices=STATUS_CHOICES,default='pending')

    def __str__(self):
        return f"Report on {self.post.slug} by {self.reported_by.slug}"

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.reported_by.username}-{self.post.name}")
            slug_candidate = base_slug
            counter = 1
            while Report.objects.filter(slug = slug_candidate).exists():
                slug_candidate=f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug_candidate
        super().save(*args, **kwargs)

class Comments(BaseModel):
    slug = models.SlugField(unique= True, blank= True)
    text = models.TextField()
    post = models.ForeignKey(Post, on_delete= models.CASCADE,related_name="comments")
    commented_by = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='comments')
    is_hide = models.BooleanField(default=False)

    def __str__(self):
        return f" Commented by {self.commented_by.username} on {self.post.slug}"

    def save(self,*args,**kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.commented_by.username}-{self.post.slug}")
            slug_candidate = base_slug
            counter = 1
            while Comments.objects.filter(slug = slug_candidate).exists():
                slug_candidate = f"{base_slug}-{counter}"
                counter+=1
            self.slug = slug_candidate
        super().save(*args, **kwargs)

class Like(BaseModel):
    slug = models.SlugField(unique= True, blank= True)
    user = models.ForeignKey(Profile, on_delete= models.CASCADE, related_name="likes")
    post = models.ForeignKey(Post, on_delete= models.CASCADE,related_name="likes")

    class Meta:
        unique_together =("user","post")
    
    def __str__(self):
        return f"Liked by {self.user.username} on {self.post.slug}"
    
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.user.username}-{self.post.slug}")
            slug_candidate = base_slug
            counter = 1
            while Like.objects.filter(slug =slug_candidate).exists():
                slug_candidate = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug_candidate
        super().save(*args, **kwargs)


class PasswordReset(models.Model):
    user = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="password_resets")
    reset_id = models.UUIDField(default=uuid.uuid4, unique=True)
    created_when = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        """Check if the reset link is older than 10 minutes"""
        from django.utils import timezone
        return timezone.now() > self.created_when + timezone.timedelta(minutes=10)

    def __str__(self):
        return f"Password reset for {self.user.username}"






