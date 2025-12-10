from django.urls import path
from .views import Home, AddPost, LikePost, AddComment, ReportPost
from .views import LoginView, RegisterView, LogoutView, ForgotPassword, ResetPassword, PasswordResetSent

urlpatterns = [
    path('', Home, name='home'),
    path('add-post/', AddPost, name='add-post'),
    path('like/<int:post_id>/', LikePost, name='like-post'),
    path('comment/<int:post_id>/', AddComment, name='add-comment'),
    path('report/<int:post_id>/', ReportPost, name='report-post'),

    path('login/', LoginView, name='login'),
    path('register/', RegisterView, name='register'),
    path('logout/', LogoutView, name='logout'),

    path('forgot-password/', ForgotPassword, name='forgot-password'),
    path('reset-password/<uuid:reset_id>/', ResetPassword, name='reset-password'),
    path('password-reset-sent/<uuid:reset_id>/', PasswordResetSent, name='password-reset-sent'),
]
