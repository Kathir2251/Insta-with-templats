from django.urls import path
from .api_views import (
    ProfileListCreateAPIView,ProfileDetatailAPIView,
    PostCreateAPIView, PostListAPIView,PostDetailAPIView,
    CreateCommentAPIView,CommentHideAPIView,CommentDeleteAPIView,CommentListAPIView,
    CreateReportAPIView,AllReportsAPIView,ReportDetailAPIView,
    LikeListCreateAPIView,LikeDetailAPIView)

urlpatterns =[
    path("profile/",ProfileListCreateAPIView.as_view(),name=""),
    path("profile/<slug:slug>/",ProfileDetatailAPIView.as_view(),name=""),


    path("posts/create/", PostCreateAPIView.as_view(), name="post-create"),
    path("posts/", PostListAPIView.as_view(), name="post-list"),
    path("posts/<slug:slug>/",PostDetailAPIView.as_view(),name="post-detail"),

 

    path("comments/", CommentListAPIView.as_view(), name="all-comments"),
    path("comments/<slug:slug>/",CreateCommentAPIView.as_view(), name="comments-create-view"),
    path("posts/<str:post_slug>/comments/<str:comment_slug>/hide/",CommentHideAPIView.as_view(), name="comments-Hide-view"),
    path("posts/<str:post_slug>/comments/<str:comment_slug>/delete/",CommentDeleteAPIView.as_view(),name="Comment-Delete"),

    path("posts/<slug:post_slug>/reports/", CreateReportAPIView.as_view()),
    path("reports/",AllReportsAPIView.as_view(),name= "All reports"),
    path("report/<slug:slug>/",ReportDetailAPIView.as_view(),name="report-update"),

    path("like/",LikeListCreateAPIView.as_view(),name = "Like-create"),
    path("like/<slug:slug>/", LikeDetailAPIView.as_view(), name="like-updation")



]
