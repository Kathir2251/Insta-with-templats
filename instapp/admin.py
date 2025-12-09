from django.contrib import admin
from .models import Profile,Post,Comments,Report,Like

# Register your models here.
admin.site.register(Profile)
admin.site.register(Post)
admin.site.register(Report)
admin.site.register(Comments)
admin.site.register(Like)

