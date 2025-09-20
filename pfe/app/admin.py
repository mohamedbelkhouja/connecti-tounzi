from django.contrib import admin
from .models import Profile, Post, PostContent, FollowersCount, Comment, Likes, Student, Teacher, Other
from .models import Question, Answer, Cours, CourComment, Message, Rattrapage
# Register your models here.
admin.site.register(Profile)
admin.site.register(Student)
admin.site.register(Teacher)
admin.site.register(Other)
admin.site.register(Post)
admin.site.register(PostContent)
admin.site.register(FollowersCount)
admin.site.register(Comment)
admin.site.register(Likes)
admin.site.register(Question)
admin.site.register(Answer)
admin.site.register(Cours)
admin.site.register(CourComment)
admin.site.register(Message)
admin.site.register(Rattrapage)
