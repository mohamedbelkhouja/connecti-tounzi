from django.db import models
from django.contrib.auth.models import User
from datetime import datetime

from django.db.models import Max
from django.utils import timezone

# Create your models here.
class Profile(models.Model):
    user = models.OneToOneField(User, primary_key=True, on_delete=models.CASCADE)
    statut = models.CharField(max_length=50, blank=True, null=True)
    photo_profil = models.FileField(upload_to='profile_photos/', blank=True, null=True)
    followers = models.ManyToManyField(User, related_name='following')

    def __str__(self):
        return self.user.username
    
class FollowersCount(models.Model):
    follower = models.CharField(max_length=1000)
    user = models.CharField(max_length=1000)

    def __str__(self):
        return self.user
    # def non_followed_user(self):
    #     return set(User.objects.filter(is_active=True)) - set(self.following.all()) - {self.user}

    # def get_notifications(self):
    #     return Notification.objects.filter(user=self.user, seen=False)


class Student(models.Model):
    profile = models.OneToOneField(Profile, primary_key=True, on_delete=models.CASCADE)
    date_birth = models.DateField(blank=True, null=True)
    registration_num = models.CharField(max_length=50, blank=True, null=True)
    date_inscri = models.DateField(blank=True, null=True)
    filiere = models.CharField(max_length=100, blank=True, null=True)
    classe = models.CharField(max_length=100, blank=True, null=True)
    group = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.profile.user.username


class Teacher(models.Model):
    profile = models.OneToOneField(Profile, primary_key=True, on_delete=models.CASCADE)
    date_birth = models.DateField(blank=True, null=True)
    speciality = models.CharField(max_length=100, blank=True, null=True)
    subjects_taught = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.profile.user.username

class Other(models.Model):
    profile = models.OneToOneField(Profile, primary_key=True, on_delete=models.CASCADE)
    profession = models.CharField(max_length=100, blank=True, null=True)
    institution_student = models.CharField(max_length=100, blank=True, null=True)
    institution_teacher = models.CharField(max_length=100, blank=True, null=True)
    university_student = models.CharField(max_length=100, blank=True, null=True)
    university_teacher = models.CharField(max_length=100, blank=True, null=True)
    diploma = models.CharField(max_length=100, blank=True, null=True)
    job = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.profile.user.username


class Question(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="questionSender")
    reciever = models.ForeignKey(User, on_delete=models.CASCADE, related_name="questionReceiver")
    text = models.CharField(max_length=255)
    posted_at = models.DateTimeField(default=datetime.now)

    def __str__(self):
        return str(self.sender) + " to " + str(self.reciever)

class Answer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answer')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(default=datetime.now)

    def __str__(self):
        return f"Answer ID: {self.id} (question: {self.question}) (user: {self.user})"

class Cours(models.Model):
    teacher = models.ForeignKey(User, on_delete=models.CASCADE, related_name="courSender")
    filiere = models.CharField(max_length=50, blank=True, null=True)
    classe = models.CharField(max_length=50, blank=True, null=True)
    group = models.CharField(max_length=50, blank=True, null=True)
    text_cour = models.TextField(max_length=140, blank=True, null=True)
    file_cour = models.FileField(upload_to='', blank=True, null=True)
    posted_at = models.DateTimeField(default=datetime.now)

    def __str__(self):
        return str(self.teacher) + " to " + str(self.filiere) + " to " + str(self.classe) + " to " + str(self.group)

    def get_filee_name(self):
        if self.file_cour:
            return self.file_cour.name
        return ""

class CourComment(models.Model):
    cour = models.ForeignKey(Cours, on_delete=models.CASCADE, related_name='courcomment')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    comment_at = models.DateTimeField(default=datetime.now)

    def __str__(self):
        return f"CourComment ID: {self.id} (cour: {self.cour}) (user: {self.user})"


class Rattrapage(models.Model):
    teachersender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="rattrapageSender")
    filiere = models.CharField(max_length=50, blank=True, null=True)
    classe = models.CharField(max_length=50, blank=True, null=True)
    group = models.CharField(max_length=50, blank=True, null=True)
    content = models.TextField(max_length=140, blank=True, null=True)
    posted_at = models.DateTimeField(default=datetime.now)

    def __str__(self):
        return str(self.teachersender) + " to " + str(self.filiere) + " to " + str(self.classe) + " to " + str(self.group)

class PostContent(models.Model):
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='content_owner')
    content_text = models.TextField(max_length=140, blank=True, null=True)
    content_file = models.FileField(upload_to='', blank=True, null=True)
    content_image = models.FileField(upload_to='posts_photos/', blank=True, null=True)
    content_video = models.FileField(upload_to='posts_video/', null=True, blank=True)

    def __str__(self):
        return f"PostContent ID: {self.id} (creator: {self.creator})"


class Post(models.Model):
    creater = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    date_created = models.DateTimeField(default=datetime.now)
    date_updated = models.DateTimeField(default=datetime.now)
    content = models.ManyToManyField(PostContent, related_name='contents', blank=True)
    # content_text = models.TextField(max_length=140, blank=True, null=True)
    # content_image = models.FileField(upload_to='posts/', blank=True, null=True)
    comment_count = models.IntegerField(default=0)
    Likes = models.IntegerField(default=0)
    savers = models.ManyToManyField(User, blank=True, related_name='saved')

    def __str__(self):
        return f"Post ID: {self.id} (creater: {self.creater})"

    def get_file_name(self):
        if self.content_file:
            return self.content_file.name
        return ""

    def get_image_name(self):
        if self.content_image:
            return self.content_image.name
        return ""

    def get_video_name(self):
        if self.content_video:
            return self.content_video.name
        return ""


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    sentiment = models.CharField(max_length=10,
                                 choices=[('Positive', 'Positive'), ('Neutral', 'Neutral'), ('Negative', 'Negative')],
                                 default='Neutral')
    sentiment_score = models.FloatField(default=0.0)
    timestamp = models.DateTimeField(default=datetime.now)

    def __str__(self):
        return f"Comment ID: {self.id} (post: {self.post})"


class Likes (models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_like')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='post_like')

    def __str__(self):
        return f"Likes ID: {self.id} (post: {self.post})"

class PostShare(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='shares')
    shared_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='shared_posts')
    shared_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Shared by {self.shared_by.username} at {self.shared_at}"


# class Notification(models.Model):
# 	user = models.ForeignKey(User, on_delete=models.CASCADE)
# 	message = models.CharField(max_length=500)
# 	link = models.CharField(max_length=500)
# 	seen = models.BooleanField(default=False)



class Message(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user")
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="from_user")
    reciepient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="to_user")
    body = models.TextField(null=True)
    date = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def sender_message(from_user, to_user, body):
        sender_message = Message(
            user=from_user,
            sender=from_user,
            reciepient=to_user,
            body=body,
            is_read=True
        )
        sender_message.save()

        reciepient_message = Message(
            user=to_user,
            sender=from_user,
            reciepient=from_user,
            body=body,
            is_read=True
        )
        reciepient_message.save()
        return sender_message

    def get_message(user):
        users = []
        messages = Message.objects.filter(user=user).values('reciepient').annotate(last=Max('date')).order_by('-last')
        for message in messages:
            users.append({
                'user': User.objects.get(pk=message['reciepient']),
                'last': message['last'],
                'unread': Message.objects.filter(user=user, reciepient__pk=message['reciepient'], is_read=False).count()
            })
        return users