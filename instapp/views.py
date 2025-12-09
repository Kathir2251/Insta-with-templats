from .models import Profile,Post,Report,Comments,Like
from .seializers import ProfileSerializer,ProfileCreateSerializer,PostSerializer,ReportSerializer,CommentSerializer,LikeSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Count, Subquery, OuterRef
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404
from django.db import DatabaseError
from rest_framework.exceptions import ValidationError



class ProfileListCreateAPIView(APIView):
    def get(self,request):
        try:
            users = Profile.objects.all()
            serializer = ProfileSerializer(users, many=True)
            return Response(serializer.data,status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    def post(self,request):
        try:
            serializer = ProfileCreateSerializer(data=request.data)
            if serializer.is_valid():
                user = serializer.save()
                return Response(ProfileSerializer(user).data,status=status.HTTP_201_CREATED)
            return Response(serializer.errors,status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        except Exception as e:
            return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class ProfileDetatailAPIView(APIView):
    def get_object(self,slug):
        try:
            return Profile.objects.get(slug=slug)
        except ObjectDoesNotExist:
            return None
        
    def get(self,request,slug):
        try:
            user = self.get_object(slug)
            if not user:
                return Response({"error":"User not Found"},status=status.HTTP_404_NOT_FOUND)
            serializer = ProfileSerializer(user)
            return Response(serializer.data,status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    def put(self,request,slug):
        try:
            user = self.get_object(slug)
            if not user:
                return Response({"error":"User not Found"},status=status.HTTP_404_NOT_FOUND)
            serializer = ProfileSerializer(user,data=request.data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data,status=status.HTTP_200_OK)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    def delete(self,request,slug):
        try:
            user = self.get_object(slug)
            if not user:
                return Response({"error":"User not Found"},status=status.HTTP_404_NOT_FOUND)
            user.delete()
            return Response({"message":"User deleted"},status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class PostCreateAPIView(APIView):
    def post(self, request):
        serializer = PostSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()  
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        
class PostListAPIView(APIView):

    def get(self, request):
        queryset = Post.objects.all()

        is_admin = request.query_params.get("is_admin") == "true"
        filter_by = request.query_params.get("filter_by")

        if is_admin:
            if filter_by == "reported_posts":
                queryset = queryset.filter(reports__isnull=False)
      
        else:
       
            queryset = queryset.exclude(reports__isnull=False)

        queryset = queryset.annotate(like_count=Count("likes")).order_by("-created_at")

        data = []
        for post in queryset:
            image_url = post.image.url if post.image else None

     
            if is_admin:
                comments = post.comments.all().order_by("-created_at")[:1]
            else:
                comments = post.comments.filter(is_hide=False).order_by("-created_at")[:1]  # only latest

     
            report_count = post.reports.count() if is_admin else 0

            post_data = {
                "slug": post.slug,
                "title": post.name,
                "image": image_url,
                "author": post.author.slug,
                "total_likes": post.likes.count(),
                "total_comments": post.comments.count(),
                "report_count": report_count,
                "recent_comments": CommentSerializer(comments, many=True).data
            }
            data.append(post_data)

        return Response(data, status=200)



class PostDetailAPIView(APIView):

    def get(self, request, slug):
        try:
            post = Post.objects.get(slug=slug)
        except Post.DoesNotExist:
            return Response({"error": "Post not found"}, status=404)

        serializer = PostSerializer(post)
        return Response(serializer.data, status=200)

    def put(self, request, slug):
        try:
            post = Post.objects.get(slug=slug)
        except Post.DoesNotExist:
            return Response({"error": "Post not found"}, status=404)

        serializer = PostSerializer(post, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response({
                "message": "Post updated successfully",
                "post": serializer.data
            }, status=200)

        return Response(serializer.errors, status=400)

    def delete(self, request, slug):
        try:
            post = Post.objects.get(slug=slug)
        except Post.DoesNotExist:
            return Response({"error": "Post not found"}, status=404)

        post.delete()
        return Response({"message": "Post deleted successfully"}, status=204)

        

class CreateCommentAPIView(APIView):
  
    def post(self, request, slug):
        try:
            post = Post.objects.get(slug=slug)
        except Post.DoesNotExist:
            return Response({"error": "Post not found"}, status=404)

        serializer = CommentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(post=post)  

            return Response({
                "message": "Comment added successfully",
                "slug": post.slug,
                "comment": serializer.data
            }, status=201)

        return Response(serializer.errors, status=400)
    
class CommentListAPIView(APIView):
    def get(self, request):
        comments = Comments.objects.all().order_by("-created_at")
        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data, status=200)

    
class CommentHideAPIView(APIView):
   
    def patch(self, request, post_slug, comment_slug):
        try:
            post = Post.objects.get(slug=post_slug)
        except Post.DoesNotExist:
            return Response({"error": "Post not found"}, status=404)

        try:
            comment = Comments.objects.get(slug=comment_slug, post=post)
        except Comments.DoesNotExist:
            return Response({"error": "Comment not found"}, status=404)

        post_owner_slug = request.data.get("post_owner_slug")

        if post_owner_slug != post.author.slug:
            return Response({"error": "You cannot hide, only post author can"}, status=403)

        comment.is_hide = True
        comment.save()

        return Response({"message": "Comment hidden successfully"})
    
class CommentDeleteAPIView(APIView):

    def delete(self, request, post_slug, comment_slug):
        try:
            post = Post.objects.get(slug=post_slug)
        except Post.DoesNotExist:
            return Response({"error": "Post not found"}, status=404)

        try:
            comment = Comments.objects.get(slug=comment_slug, post=post)
        except Comments.DoesNotExist:
            return Response({"error": "Comment not found"}, status=404)

        post_owner_slug = request.data.get("post_owner_slug")

        if post_owner_slug != post.author.slug:
            return Response({"error": "Only post author can delete comment"}, status=403)

        comment.delete()
        return Response({"message": "Comment deleted successfully"}, status=200)


    
   
class CreateReportAPIView(APIView):

    def post(self, request, post_slug):  
        try:
            post = Post.objects.get(slug=post_slug)
        except Post.DoesNotExist:
            return Response({"error": "Post not found"}, status=404)

        reporter_slug = request.data.get("reporter_slug")
        reason = request.data.get("reason")

        if not reporter_slug:
            return Response({"error": "reporter_slug required"}, status=400)
        if not reason:
            return Response({"error": "reason required"}, status=400)

        try:
            reporter = Profile.objects.get(slug=reporter_slug)
        except Profile.DoesNotExist:
            return Response({"error": "Reporter not found"}, status=404)

        if Report.objects.filter(post=post, reported_by=reporter).exists():
            return Response({"error": "Already reported this post"}, status=409)

        serializer = ReportSerializer(data={
            "reason": reason,
            "reported_by_slug": reporter_slug,
            "post_slug": post_slug
        })

        if serializer.is_valid():
            serializer.save()
            return Response({
                "message": "Report submitted successfully",
                "report": serializer.data
            }, status=201)

        return Response(serializer.errors, status=400)


class AllReportsAPIView(APIView):
    
    def get(self, request):
        reports = Report.objects.select_related("post", "reported_by") \
                                .order_by("-created_at")  

        data = []
        for report in reports:
            data.append({
                "report_slug": report.slug,
                "status": report.status,
                "reason": report.reason,
                "reported_at": report.created_at,
                "post": {
                    "post_slug": report.post.slug,
                    "name": report.post.name,
                    "author_slug": report.post.author.slug,
                },
                "reported_by": {
                    "user_slug": report.reported_by.slug,
                    "username": report.reported_by.username,
                }
            })

        return Response({
            "total_reports": reports.count(),
            "reports": data
        }, status=200)
    
class ReportDetailAPIView(APIView):
 
    def get_object(self, slug):
        try:
            return Report.objects.get(slug=slug)
        except ObjectDoesNotExist:
            return None

    def get(self, request, slug):
        try:
            report = self.get_object(slug)
            if not report:
                return Response({"error": "Report not found"}, status=status.HTTP_404_NOT_FOUND)
            serializer = ReportSerializer(report)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def put(self, request, slug):
        try:
            report = self.get_object(slug)
            if not report:
                return Response({"error": "Report not found"}, status=status.HTTP_404_NOT_FOUND)
            serializer = ReportSerializer(report, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def delete(self, request, slug):
        try:
            report = self.get_object(slug)
            if not report:
                return Response({"error": "Report not found"}, status=status.HTTP_404_NOT_FOUND)
            report.delete()
            return Response({"message": "Report deleted"}, status=status.HTTP_204_NO_CONTENT)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    

class LikeListCreateAPIView(APIView):

    def get(self, request):
        likes = Like.objects.all()
        serializer = LikeSerializer(likes, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = LikeSerializer(data=request.data)
        if serializer.is_valid():
            like = serializer.save()
            return Response(LikeSerializer(like).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LikeDetailAPIView(APIView):

    def get(self, request, slug):
        try:
            like = get_object_or_404(Like, slug=slug)
            serializer = LikeSerializer(like)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {"error": "Unexpected error occurred", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def put(self, request, slug):
        try:
            like = get_object_or_404(Like, slug=slug)
            serializer = LikeSerializer(like, data=request.data, partial=False)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        except ValidationError as val_err:
            return Response(
                {"error": "Validation failed", "details": val_err.detail},
                status=status.HTTP_400_BAD_REQUEST
            )
        except DatabaseError as db_err:
            return Response(
                {"error": "Database error occurred", "details": str(db_err)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        except Exception as e:
            return Response(
                {"error": "Unexpected error occurred", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def patch(self, request, slug):
        try:
            like = get_object_or_404(Like, slug=slug)
            serializer = LikeSerializer(like, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        except ValidationError as val_err:
            return Response(
                {"error": "Validation failed", "details": val_err.detail},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {"error": "Unexpected error occurred", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def delete(self, request, slug):
        try:
            like = get_object_or_404(Like, slug=slug)
            like.delete()
            return Response(
                {"message": "Like deleted successfully"},
                status=status.HTTP_204_NO_CONTENT
            )
        except Exception as e:
            return Response(
                {"error": "Unexpected error occurred", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
