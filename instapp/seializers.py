from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from .models import Profile,Post,Comments,Report,Like

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ['slug','username','email','is_admin','created_at','updated_at']
        read_only_fields = ['slug']

class ProfileCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ['username','email','password']
    
    def validate_password(self,value:str)-> str:
        return make_password(value)
    
class PostSerializer(serializers.ModelSerializer):
    author_slug = serializers.SlugRelatedField(
        slug_field = "slug",
        queryset = Profile.objects.all(),
        source = 'author'
    )
    
    like_count = serializers.SerializerMethodField(read_only=True)
    report_count = serializers.IntegerField(read_only=True)
    last_comment = serializers.CharField(read_only=True)
    
    

    class Meta:
        model = Post
        fields = ['slug','name','category','image','author_slug','like_count',"report_count","last_comment"]
        read_only_fields = ['slug','like_count']

    def get_like_count(self, obj):
        return obj.likes.count()

class ReportSerializer(serializers.ModelSerializer):
    reported_by_slug = serializers.SlugRelatedField(
        slug_field ="slug",
        queryset = Profile.objects.all(),
        source = 'reported_by'
    )
    post_slug = serializers.SlugRelatedField(
        slug_field = "slug",
        queryset = Post.objects.all(),
        source = 'post'
    )
    class Meta:
        model = Report
        fields = ['slug','reason','status','reported_by_slug','post_slug']
        read_only_fields = ['slug','status']

    class Meta:
        model = Report
        fields = ['slug','reason','status','reported_by_slug','post_slug']
        read_only_fields = ['status']

class CommentSerializer(serializers.ModelSerializer):
    commented_by_slug = serializers.SlugRelatedField(
        slug_field = "slug",
        queryset = Profile.objects.all(),
        source = 'commented_by'
    )
    post_slug = serializers.SlugRelatedField(
        slug_field = "slug",
        queryset = Post.objects.all(),
        source = 'post'
    )
    class Meta:
        model = Comments
        fields = ['slug','text','is_hide','commented_by_slug','post_slug',]
        read_only_fields = ['slug']

class LikeSerializer(serializers.ModelSerializer):
    user_slug = serializers.SlugRelatedField(
        slug_field = 'slug',
        queryset = Profile.objects.all(),
        source = 'user'
    )
    post_slug = serializers.SlugRelatedField(
        slug_field = 'slug',
        queryset = Post.objects.all(),
        source = 'post'
    )
    class Meta:
        model = Like
        fields = ['slug','user_slug','post_slug']
        read_only_fields = ['slug']



          
   