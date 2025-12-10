from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Post, Comments, Like, Report
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.core.mail import EmailMessage
from django.utils import timezone
from django.urls import reverse
from .models import PasswordReset
from .models import Profile


@login_required
def Home(request):
    posts = Post.objects.all().order_by("-created_at")
    for post in posts:
        post.like_count = Like.objects.filter(post=post).count()
        post.last_comment = Comments.objects.filter(post=post).order_by('-created_at').first()
        post.liked_by_user = Like.objects.filter(post=post, user=request.user).exists()
        post.all_comments = Comments.objects.filter(post=post).order_by('created_at')  
    return render(request, 'index.html', {"posts": posts})




@login_required
def AddPost(request):
    if request.method == "POST":
        name = request.POST.get("caption") 
        category = request.POST.get("category", "other")  
        image = request.FILES.get("image")

        Post.objects.create(author=request.user, name=name, category=category, image=image)

        messages.success(request, "Post created")
        return redirect("home")
    return render(request, "add_post.html")



@login_required
def LikePost(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    like = Like.objects.filter(post=post, user=request.user)
    if like.exists():
        like.delete()
    else:
        Like.objects.create(post=post, user=request.user)
    return redirect("home")


@login_required
def AddComment(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    Comments.objects.create(
        post=post,
        commented_by=request.user,
        text=request.POST.get("comment")
    )
    return redirect("home")



@login_required
def ReportPost(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.method == "POST":
        reason = request.POST.get("reason")
        if reason: 
            Report.objects.create(
                post=post,
                reported_by=request.user,
                reason=reason
            )
            messages.success(request, "Reported successfully")
    return redirect("home")



def RegisterView(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        user_data_has_error = False

        if Profile.objects.filter(username=username).exists():
            user_data_has_error = True
            messages.error(request, 'Username already exists')

        if Profile.objects.filter(email=email).exists():
            user_data_has_error = True
            messages.error(request, 'Email already exists')

        if len(password) < 5:
            user_data_has_error = True
            messages.error(request, 'Password must be at least 5 characters')

        if not user_data_has_error:
            Profile.objects.create_user(
                first_name=first_name,
                last_name=last_name,
                username=username,
                email=email,
                password=password
            )
            messages.success(request, 'Account created. Login now')
            return redirect('login')

        return redirect('register')

    return render(request, 'register.html')


def LoginView(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('home')
        messages.error(request, 'Invalid username or password')
        return redirect('login')

    return render(request, 'login.html')


def LogoutView(request):
    logout(request)
    return redirect('login')


def ForgotPassword(request):
    if request.method == 'POST':
        email = request.POST.get('email')

        try:
            user = Profile.objects.get(email=email)  # Use Profile instead of User
            token = PasswordReset.objects.create(user=user)

            reset_url = request.build_absolute_uri(
                reverse('reset-password', kwargs={'reset_id': token.reset_id})
            )

            email_message = EmailMessage(
                'Reset Your Password',
                f'Click this link to reset your password:\n\n{reset_url}',
                settings.EMAIL_HOST_USER,
                [email]
            )
            email_message.send()

            messages.success(request, "Password reset link sent")
            return redirect('password-reset-sent', reset_id=token.reset_id)

        except Profile.DoesNotExist:
            messages.error(request, 'Email not found')
            return redirect('forgot-password')

    return render(request, 'forgot_password.html')


def PasswordResetSent(request, reset_id):
    if PasswordReset.objects.filter(reset_id=reset_id).exists():
        return render(request, 'password_reset_sent.html')
    messages.error(request, 'Invalid reset link')
    return redirect('forgot-password')


def ResetPassword(request, reset_id):
    try:
        reset_obj = PasswordReset.objects.get(reset_id=reset_id)
    except PasswordReset.DoesNotExist:
        messages.error(request, 'Invalid or expired reset link')
        return redirect('forgot-password')

    if request.method == 'POST':
        pwd = request.POST.get('password')
        cpwd = request.POST.get('confirm_password')

        error = False

        if pwd != cpwd:
            error = True
            messages.error(request, 'Passwords do not match')

        if len(pwd) < 5:
            error = True
            messages.error(request, 'Password too short')

        if timezone.now() > reset_obj.created_when + timezone.timedelta(minutes=10):
            reset_obj.delete()
            error = True
            messages.error(request, 'Reset link expired')

        if not error:
            user = reset_obj.user
            user.set_password(pwd)
            user.save()
            reset_obj.delete()
            messages.success(request, 'Password reset successful, Login now')
            return redirect('login')

        return redirect('reset-password', reset_id=reset_id)

    return render(request, 'reset_password.html')