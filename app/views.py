import smtplib
import ssl
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import matplotlib
from django.core.paginator import Paginator

matplotlib.use('Agg')
from django.shortcuts import redirect, render
from django.http import HttpResponse
from django.contrib.auth.models import User
from django.contrib import messages
from datetime import datetime
from django.contrib.auth import authenticate, login, logout
from django.core.exceptions import ObjectDoesNotExist
from django.contrib.auth.decorators import login_required
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
import django
from django.utils.encoding import force_str
django.utils.encoding.force_text = force_str
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth import get_user_model
from django.utils.encoding import force_text
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils.encoding import smart_bytes
from django.views.decorators.http import require_http_methods

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import pandas as pd
import matplotlib.pyplot as plt
from collections import Counter
import io
import base64
from django.db.models import Sum, Q

from .models import Profile, Student, Teacher, Other, Question, Answer
from .models import Cours, CourComment, Rattrapage, Message
from .models import PostContent, Post, FollowersCount, Comment, Likes, PostShare


# Create your views here.
@login_required
def home(request):
    user_profile = get_object_or_404(Profile, user=request.user)

    # Get the list of usernames the current user is following
    followings = FollowersCount.objects.filter(follower=request.user.username)
    following_usernames = [following.user for following in followings]

    suggestions = User.objects.exclude(username__in=following_usernames + [request.user.username])

    # Get posts from users the current user is following
    posts = Post.objects.filter(creater__username__in=following_usernames + [request.user.username]).order_by(
        '-date_created')

    paginator = Paginator(posts, 10)  # Show 10 posts per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'post_list_partial.html', {'page_obj': page_obj})

    context = {
        'user_profile': user_profile,
        'posts': posts,
        'suggestions': suggestions,
        'page_obj': page_obj
    }

    return render(request, 'index.html', context)



def send_email(sender_email, password, text_html, receiver_email, subject="Cprotect", image_paths=None):
    message = MIMEMultipart("related")
    message["Subject"] = subject
    message["From"] = sender_email
    message["To"] = receiver_email

    # Create the HTML part
    part2 = MIMEText(text_html, "html")
    message.attach(part2)

    # Attach the images
    if image_paths:
        for i, image_path in enumerate(image_paths):
            with open(image_path, 'rb') as img:
                mime_image = MIMEImage(img.read())
                mime_image.add_header('Content-ID', f'<image{i+1}>')
                mime_image.add_header('Content-Disposition', 'inline', filename=f"image{i+1}.jpg")
                message.attach(mime_image)

    # Create secure connection with server and send email
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(sender_email, password)
        server.sendmail(sender_email, receiver_email, message.as_string())

def send_verification_email(user, sender_email, password, request):
    token = default_token_generator.make_token(user)
    uid = urlsafe_base64_encode(smart_bytes(user.pk))
    verification_url = f"{request.scheme}://{request.get_host()}/verify/{uid}/{token}"

    # Custom message for the email
    custom_message = (f"Hello {user.username}, welcome to our plateforme 🤗 "
                      f"please verify your email address by clicking the link below:")

    # Render the email template with the custom message and verification URL
    message = render_to_string('verification_email.html', {
        'user': user,
        'verification_url': verification_url,
        'custom_message': custom_message,
    })

    # Paths to the images you want to attach
    image_paths = [
        'static/img/logo_connecty.jpg',
        'static/img/undraw_online_ad_re_ol62.jpg'
    ]

    # Send the verification email
    send_email(sender_email, password, message, user.email, subject="Email Verification", image_paths=image_paths)

def signup(request):
    if request.method == "POST":
        # Retrieve form data
        username = request.POST['username']
        fname = request.POST['fname']
        lname = request.POST['lname']
        email = request.POST['email']
        pass1 = request.POST['pass1']
        pass2 = request.POST['pass2']
        photo_profil = request.FILES.getlist('file')
        statut = request.POST['statut']
        profession = request.POST.get('profession')

        if User.objects.filter(username=username):
            messages.error(request, "Username already exists! Please try another username.")
        elif User.objects.filter(email=email):
            messages.error(request, "Email already registered!")
        elif len(username) > 10:
            messages.error(request, "Username must be under 10 characters!")
        elif pass1 != pass2:
            messages.error(request, "Passwords didn't match!")
        elif not username.isalnum():
            messages.error(request, "Username must be alphanumeric!")
        else:
            # Create user
            myuser = User.objects.create_user(username, email, pass1)
            myuser.first_name = fname
            myuser.last_name = lname
            myuser.save()

            # Create or update profile
            profile, created = Profile.objects.get_or_create(user=myuser)
            profile.statut = statut
            if photo_profil:
                profile.photo_profil = photo_profil[0]

            if statut == 'student':
                student = Student.objects.create(profile=profile)
                student.date_birth = request.POST['birthDateStudent']
                student.registration_num = request.POST['num_inscri']
                student.date_inscri = request.POST['InscriDate']
                student.filiere = request.POST['filiere']
                student.classe = request.POST['classe']
                student.group = request.POST['group']
                student.save()
            elif statut == 'teacher':
                teacher = Teacher.objects.create(profile=profile)
                teacher.date_birth = request.POST['birthDateTeacher']
                teacher.speciality = request.POST['speciality']
                teacher.subjects_taught = request.POST['Subjects_taught']
                teacher.save()
            else:
                other = Other.objects.create(profile=profile)
                other.profession = profession
                if profession == 'etudiant_etrange':
                    other.institution_student = request.POST['institution_student']
                    other.university_student = request.POST['university_student']
                elif profession == 'prof_etrange':
                    other.institution_teacher = request.POST['institution_teacher']
                    other.university_teacher = request.POST['university_teacher']
                elif profession == 'diplome':
                    other.diploma = request.POST['diplome']
                else:
                    other.job = request.POST['job']
                other.save()

            profile.save()
            # Send verification email
            sender_email = 'raidasiala1@gmail.com'  # Replace with your sender email address
            password = 'izqk rgzo qjqn litu'  # Replace with your email account password
            send_verification_email(myuser, sender_email, password, request)

            messages.success(request,
                             f"Hello {username}, your account has been successfully created. Please check your email to verify your account.")
            return render(request, "wait.html")

    return render(request, "signup.html")

@login_required
def create_post(request):
    if request.method == 'POST':
        text = request.POST.get('text')
        pic = request.FILES.get('picture')
        video = request.FILES.get('video')
        file = request.FILES.get('file')
        try:
            post = Post.objects.create(creater=request.user)
            post_content = PostContent.objects.create(
                creator=request.user,
                content_text=text,
                content_image=pic,
                content_video=video,
                content_file=file
            )
            post.content.add(post_content)
            messages.success(request, "Post Uploaded")
            return redirect('home')
        except Exception as e:
            return HttpResponse(e)
    else:
        return redirect('home')


def like(request, post_id):
    user = request.user
    post = Post.objects.get(id=post_id)
    current_like = post.Likes
    liked = Likes.objects.filter(user=user, post=post).count()
    if not liked:
        liked = Likes.objects.create(user=user, post=post)
        current_like += 1
    else:
        liked = Likes.objects.filter(user=user, post=post).delete()
        current_like -= 1

    post.Likes = current_like
    post.save()
    return redirect('home')


def likes(request):
    # Get IDs of posts liked by the current user
    liked_post_ids = Likes.objects.filter(user=request.user).values_list('post_id', flat=True)
    # Fetch posts with IDs in the liked_post_ids list
    liked_posts = Post.objects.filter(id__in=liked_post_ids)
    return render(request, 'likes.html', {'posts': liked_posts})

def post_likes(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    likes = Likes.objects.filter(post=post)
    liked_users = [like.user for like in likes]

    # Assuming that user profiles exist and handling the case of no likes
    liked_users = [{'first_name': user.first_name, 'last_name': user.last_name, 'profile': user.profile} for user in liked_users]

    return render(request, 'post_likes.html', {'liked_users': liked_users})


def reels(request):
    return render(request, 'reels.html')


@login_required
def share_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    # Create a PostShare object to track the share
    share = PostShare.objects.create(post=post, shared_by=request.user)

    return redirect('home')


@csrf_exempt
def save_post(request, id):
    if request.method == 'PUT':
        post = get_object_or_404(Post, pk=id)
        try:
            post.savers.add(request.user)
            post.save()
            messages.success(request, "Post Saved successfully")
            return HttpResponse(status=204)
        except Exception as e:
            return HttpResponse(str(e), status=500)
    else:
        return HttpResponse("Method must be 'PUT'", status=405)


@csrf_exempt
@require_http_methods(["PUT"])
def unsave_post(request, id):
    if request.user.is_authenticated:
        try:
            post = get_object_or_404(Post, pk=id)
            post.savers.remove(request.user)
            post.save()
            messages.error(request, "Post Unsaved !")
            return HttpResponse(status=204)
        except Exception as e:
            return HttpResponse(status=400)
    else:
        return JsonResponse({"error": "User not authenticated"}, status=401)

def saves(request):
    # Fetch saved posts for the current user
    saved_posts = Post.objects.filter(savers=request.user)
    return render(request, 'saves.html', {'posts': saved_posts})

def get_saved_posts(request):
    # Fetch saved posts for the current user
    saved_posts = Post.objects.filter(savers=request.user)

    # Render saved posts data (replace this with your actual rendering logic)
    saved_posts_data = {
        'posts': [
            {
                'id': post.id,
                # Add other fields you want to include in the response
            }
            for post in saved_posts
        ]
    }

    # Return saved posts data as JSON response
    return JsonResponse(saved_posts_data)

def sentiment_scores(sentence):
    sid_obj = SentimentIntensityAnalyzer()
    sentiment_dict = sid_obj.polarity_scores(sentence)

    if sentiment_dict['compound'] >= 0.05:
        sentiment = "Positive"
    elif sentiment_dict['compound'] <= -0.05:
        sentiment = "Negative"
    else:
        sentiment = "Neutral"

    return sentiment, sentiment_dict['compound']


def add_comment(request, post_id):
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        user = request.user  # Assuming the user is authenticated
        comment_text = request.POST.get('comment_text')

        if comment_text:
            sentiment, sentiment_score = sentiment_scores(comment_text)
            # Create and save the comment with sentiment
            comment = Comment.objects.create(
                post=post,
                user=user,
                content=comment_text,
                sentiment=sentiment,
                sentiment_score=sentiment_score
            )

            # Increment the comment count in the post
            post.comment_count += 1
            post.save()

            messages.success(request, "Comment Uploaded")
    return redirect('home')

def update_comment(request, post_id, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)

    if request.method == 'POST':
        comment_text = request.POST.get('comment_text')
        if comment_text:
            comment.content = comment_text
            comment.timestamp = datetime.now()
            comment.save()
            return redirect('home')
        else:
            # Handle if comment_text is empty
            pass

def view_comments(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    comments = post.comments.all()
    return render(request, 'comments.html', {'post': post, 'comments': comments})

def comments_on_posts(request):
    user_comments = Comment.objects.filter(user=request.user).select_related('post')
    posts = {}
    for comment in user_comments:
        if comment.post.id not in posts:
            posts[comment.post.id] = {
                'post': comment.post,
                'comments': []
            }
        posts[comment.post.id]['comments'].append(comment)
    return render(request, 'comments.html', {'posts': posts.values()})

@login_required
def delete_comment(request, comment_id):
        comment = Comment.objects.get(id=comment_id)
        comment.delete()
        return redirect('home')

def edit(request, post_id):
    post = Post.objects.get(id=post_id)
    return render(request,'edit_post.html', {'post': post})

def edit_post(request, post_id):
    try:
        post = Post.objects.get(id=post_id)
    except Post.DoesNotExist:
        return HttpResponse("Post not found.")

    if request.method == 'POST':
        cont_text = request.POST.get('text')
        cont_pic = request.FILES.get('picture')
        cont_video = request.FILES.get('video')
        cont_file = request.FILES.get('file')

        post_content = post.content.first()
        if post_content:
            # Mise à jour du contenu texte
            post_content.content_text = cont_text

            # Vérifiez si de nouveaux fichiers, images ou vidéos ont été fournis
            if cont_pic:
                post_content.content_image = cont_pic
            if cont_video:
                post_content.content_video = cont_video
            if cont_file:
                post_content.content_file = cont_file

            post_content.save()

            # Mettre à jour la date de mise à jour du post
            post.date_created = datetime.now()
            post.save()
            messages.success(request, "Post Updated Successfully")

        return redirect('home')
    else:
        # Récupérer les anciennes informations du post pour les afficher dans le formulaire
        post_content = post.content.first()
        if post_content:
            context = {
                'post': post,
                'cont_text': post_content.content_text,
                'cont_pic_name': post_content.get_image_name(),
                'cont_video_name': post_content.get_video_name(),
                'cont_file_name': post_content.get_file_name()
            }
            return render(request, 'edit_post.html', context)
        else:
            return HttpResponse("Post content not found.")

@login_required
def delete_post(request, post_id):
        post = Post.objects.get(id=post_id)
        post.content.all().delete()
        post.delete()
        messages.error(request, "Post deleted!")
        return redirect('home')


def UserSearch(request):
    query = request.GET.get('q')
    context = {}
    if query:
        users = User.objects.filter(Q(username__icontains=query))

        # Paginator
        paginator = Paginator(users, 8)
        page_number = request.GET.get('page')
        users_paginator = paginator.get_page(page_number)

        context = {
            'users': users_paginator,
        }

    return render(request, 'search.html', context)

def signin(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        pass1 = request.POST.get('pass1')

        try:
            user = User.objects.get(email=email)
        except ObjectDoesNotExist:
            user = None

        if user is not None and user.check_password(pass1):
            login(request, user)
            fname = user.first_name
            messages.success(request, "Logged in successfully.")
            return redirect('home')
            # return render(request, "index.html", {'fname': fname})
        else:
            messages.error(request, "Invalid email or password.")
            return redirect('signin')

    return render(request, "signin.html")


@login_required
def signout(request):
    logout(request)
    messages.success(request, "logged out successfully")
    return redirect('signin')


# @login_required
# def notifications(request):
#   noti = Notification.objects.filter(user=request.user, seen = False)
#   noti = serializers.serialize('json', noti)
#   return JsonResponse({'data':noti})

def profile(request, username):
    user = get_object_or_404(User, username=username)
    user_profile = get_object_or_404(Profile, user=user)

    is_teacher_profile = hasattr(user_profile, 'teacher')
    is_student_profile = hasattr(user_profile, 'student')


    teachers = Teacher.objects.all()
    students = Student.objects.all()
    questions = Question.objects.all()
    cours = Cours.objects.all()
    rattrapages = Rattrapage.objects.all()

    # Get questions sent by the user
    questions_sent = Question.objects.filter(sender=request.user)

    questions_received = Question.objects.filter(reciever=user)
    shared_posts = PostShare.objects.filter(shared_by=user).order_by('-shared_at')

    saved_posts = request.user.saved.all()

    shared_cours = None
    if is_teacher_profile:
        teacher_profile = user_profile.teacher
        shared_cours = Cours.objects.filter(teacher=teacher_profile.profile.user)

    relevant_cours = None
    relevant_rattrapage = None
    if is_student_profile:
        student_profile = user_profile.student
        relevant_cours = Cours.objects.filter(
            filiere=student_profile.filiere,
            classe=student_profile.classe,
            # group=student_profile.group
        )
        relevant_rattrapage = Rattrapage.objects.filter(
            filiere=student_profile.filiere,
            classe=student_profile.classe,
            group=student_profile.group
        )

    user_followers = len(FollowersCount.objects.filter(user=user_profile))
    user_following = len(FollowersCount.objects.filter(follower=user_profile))
    is_following = FollowersCount.objects.filter(user=user_profile, follower=request.user.profile).exists()
    followers = user_profile.followers.all()

    followings = FollowersCount.objects.filter(follower=request.user.username)
    following_usernames = [following.user for following in followings]
    suggestions = User.objects.exclude(username__in=following_usernames + [request.user.username])

    can_see_posts = is_following or user == request.user

    posts = Post.objects.filter(creater=user).order_by('-date_created')

    context = {
        'user_profile': user_profile,
        'user_followers': user_followers,
        'user_following': user_following,
        'is_following': is_following,
        'followers': followers,
        'suggestions': suggestions,
        'can_see_posts' : can_see_posts,
        'posts': posts,
        'posts_count': posts.count(),
        'shared_posts': shared_posts,
        'saved_posts': saved_posts,
        'teachers': teachers,
        'students': students,
        'questions': questions,
        'questions_received': questions_received,
        'questions_sent': questions_sent,  # Add this to pass questions sent by the user to the template
        'cours': cours,
        'shared_cours': shared_cours,
        'relevant_cours': relevant_cours,
        'rattrapages': rattrapages,
        'relevant_rattrapage': relevant_rattrapage,
        'is_teacher_profile': is_teacher_profile,
        'is_student_profile': is_student_profile,
    }

    return render(request, "profile.html", context)


@login_required
def edit_profile(request):
    # Fetch the profile object corresponding to the logged-in user
    profile = Profile.objects.get(user=request.user)
    user = request.user

    if request.method == 'POST':
        # Handle form submission to update profile information
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        profile.statut = request.POST.get('statut', '')

        # Additional fields for Students
        if profile.statut == 'student':
            student, created = Student.objects.get_or_create(profile=profile)
            student.date_birth = request.POST.get('date_birth', '')
            student.registration_num = request.POST.get('registration_num', '')
            student.date_inscri = request.POST.get('date_inscri', '')
            student.filiere = request.POST.get('filiere', '')
            student.classe = request.POST.get('classe', '')
            student.group = request.POST.get('group', '')
            student.save()

        # Additional fields for Teachers
        elif profile.statut == 'teacher':
            teacher, created = Teacher.objects.get_or_create(profile=profile)
            teacher.date_birth = request.POST.get('date_birth', '')
            teacher.speciality = request.POST.get('speciality', '')
            teacher.subjects_taught = request.POST.get('subjects_taught', '')
            teacher.save()

        # Additional fields for Others
        elif profile.statut == 'Others':
            other, created = Other.objects.get_or_create(profile=profile)
            other.diploma = request.POST.get('diploma', '')
            other.institution_teacher = request.POST.get('Institution', '')
            other.university_teacher = request.POST.get('University', '')
            other.institution_student = request.POST.get('Institution_etudiant', '')
            other.university_student = request.POST.get('University_etudiant', '')
            other.job = request.POST.get('job', '')
            other.save()

        # Handle profile picture upload
        if 'photo_profil' in request.FILES:
            profile.photo_profil = request.FILES['photo_profil']

        # Save the updated user and profile
        user.save()
        profile.save()
        messages.success(request, "Profil Updated Successfully")

        # Redirect to the user's profile page with the appropriate username
        return redirect('profile', username=request.user.username)

    # Render the edit_profile.html template with the profile object
    return render(request, 'update_profile.html', {'profile': profile})

def delete_account(request):
    if request.method == 'POST':
        if request.POST.get('confirm_delete') == 'yes':
            # Get the current user and delete their account
            user = request.user
            user.delete()
            # Redirect to a relevant page after deletion
            return redirect('signup')  # Assuming 'home' is the name of your homepage URL pattern
        else:
            # Handle cancel action
            return redirect('profile')  # Redirect to homepage or another relevant page if cancel is clicked
    return render(request, 'confirm_delete_account.html')

def confirm_delete_account (request):
    return render(request,'confirm_delete_account.html')


def create_rattrapage(request):
    if request.method == 'POST':
        content = request.POST.get('rattrapage_text')
        filiere_selection = request.POST.get('filiere_selection')
        class_selection = request.POST.get('class_selection')
        group_selection = request.POST.get('group_selection')
        try:
            # Utilisation du teacher associé à l'utilisateur actuel
            rattrapage = Rattrapage.objects.create(teachersender=request.user, content=content, filiere=filiere_selection, classe=class_selection,
                                        group=group_selection)
            return redirect(reverse('profile', kwargs={'username': request.user.username}))
        except Exception as e:
            return HttpResponse(e)
    else:
        return redirect(reverse('profile', kwargs={'username': request.user.username}))

@login_required
def create_question(request):
    if request.method == 'POST':
        text = request.POST.get('question_text')
        teacher_username = request.POST.get('teacher_selection')
        receiver_user = User.objects.get(username=teacher_username)
        try:
            question = Question.objects.create(sender=request.user, text=text, reciever=receiver_user)
            return redirect(reverse('profile', kwargs={'username': request.user.username}))
        except Exception as e:
            return HttpResponse(e)
    else:
        return redirect(reverse('profile', kwargs={'username': request.user.username}))

def delete_question(request, question_id):
    question = Question.objects.get(id=question_id)
    question.delete()
    return redirect(reverse('profile', kwargs={'username': request.user.username}))

def add_answer(request, question_id):
    if request.method == 'POST':
        question = get_object_or_404(Question, id=question_id)
        user = request.user  # Assuming the user is authenticated
        answer_text = request.POST.get('answer_text')

        if answer_text:
            # Create and save the comment
            answer = Answer.objects.create(question=question, user=user, content=answer_text)

            # Increment the comment count in the post
            answer.save()
            return redirect(reverse('profile', kwargs={'username': request.user.username}))
    else:
        return redirect(reverse('profile', kwargs={'username': request.user.username}))


@login_required
def add_cours(request):
    if request.method == 'POST':
        cour_text = request.POST.get('text_cour')
        cour_file = request.FILES.get('filee')
        filiere_selection = request.POST.get('filiere_selection')
        class_selection = request.POST.get('class_selection')
        # group_selection = request.POST.get('group_selection')
        try:
            # Utilisation du teacher associé à l'utilisateur actuel
            cour = Cours.objects.create(teacher=request.user, text_cour=cour_text, file_cour=cour_file, filiere=filiere_selection, classe=class_selection,
                                        )
            return redirect(reverse('profile', kwargs={'username': request.user.username}))
        except Exception as e:
            return HttpResponse(e)
    else:
        return redirect(reverse('profile', kwargs={'username': request.user.username}))

def list_cours(request, username=None):
    # If a username is provided, we are viewing that user's courses
    if username:
        user = get_object_or_404(User, username=username)
    else:
        # If no username is provided, we are viewing the logged-in user's courses
        user = request.user

    user_profile = user.profile

    # Get the courses shared by the user (if the user is a teacher)
    shared_cours = None
    if hasattr(user_profile, 'teacher'):
        teacher_profile = user_profile.teacher
        shared_cours = Cours.objects.filter(teacher=teacher_profile.profile.user)

    # Get the courses relevant to the student (if the user is a student)
    relevant_cours = None
    if hasattr(user_profile, 'student'):
        student_profile = user_profile.student
        relevant_cours = Cours.objects.filter(filiere=student_profile.filiere, classe=student_profile.classe)

    context = {
        'shared_cours': shared_cours,
        'relevant_cours': relevant_cours,
        'viewing_profile': user,  # Pass the profile being viewed
    }

    return render(request, 'list_cours.html', context)

def add_cour_comment(request, cour_id):
    if request.method == 'POST':
        cour = get_object_or_404(Cours, id=cour_id)
        user = request.user  # Assuming the user is authenticated
        courcomment_text = request.POST.get('courcomment_text')

        if courcomment_text:
            # Create and save the comment
            courcomment = CourComment.objects.create(cour=cour, user=user, content=courcomment_text)

            # Increment the comment count in the cour
            courcomment.save()
            return redirect('list_cours')
    else:
        return redirect('list_cours')

def up_cour(request, cour_id):
    cour = Cours.objects.get(id=cour_id)
    students = Student.objects.all()
    return render(request,'edit_cour.html', {'cour': cour, 'students': students})


def edit_cour(request, cour_id):
    try:
        cour = Cours.objects.get(id=cour_id)
    except Cours.DoesNotExist:
        return HttpResponse("Cour not found.")

    if request.method == 'POST':
        # Récupérer les données du formulaire
        cour_text = request.POST.get('text_cour')
        cour_file = request.FILES.get('filee')
        filiere_selection = request.POST.get('filiere_selection')
        class_selection = request.POST.get('class_selection')

        # Mettre à jour les champs du cours avec les nouvelles valeurs seulement si elles sont différentes des anciennes valeurs
        if cour_text != cour.text_cour:
            cour.text_cour = cour_text
        if cour_file:
            cour.file_cour = cour_file
        if filiere_selection != cour.filiere:
            cour.filiere = filiere_selection
        if class_selection != cour.classe:
            cour.classe = class_selection

        # Enregistrer les modifications
        cour.posted_at = datetime.now()
        cour.save()

        return redirect('list_cours')
    else:
        # Si la méthode HTTP n'est pas POST, afficher simplement le formulaire avec les données actuelles du cours
        context = {
            'cour': cour,
        }
        return render(request, 'edit_cour.html', context)

@login_required
def delete_cour(request, cour_id):
        cour = Cours.objects.get(id=cour_id)
        cour.delete()
        return redirect('list_cours')

def Followers_count(request, username):
    if request.method == 'POST':
        value = request.POST['value']
        user = request.POST['user']
        follower = request.POST['follower']
        if value == 'follow':
            followers_cnt = FollowersCount.objects.create(follower=follower, user=user)
            followers_cnt.save()
        else:
            followers_cnt = FollowersCount.objects.get(follower=follower, user=user)
            followers_cnt.delete()
    follower_count = FollowersCount.objects.filter(user=username).count()
    context = {
        'username': username,
        'follower_count': follower_count,
    }
    return redirect('/profile/{}/'.format(username), context)

@login_required
def followers_list(request, username):
    user_profile = get_object_or_404(Profile, user__username=username)
    followers = FollowersCount.objects.filter(user=username)
    followers_list = []
    for follower in followers:
        follower_profile = Profile.objects.get(user__username=follower.follower)
        followers_list.append(follower_profile)

    return render(request, "followers.html", {'user_profile': user_profile, 'followers': followers_list})

@login_required
def followings_list(request, username):
    user_profile = get_object_or_404(Profile, user__username=username)
    followings = FollowersCount.objects.filter(follower=username)
    followings_list = []
    for following in followings:
        following_profile = Profile.objects.get(user__username=following.user)
        followings_list.append(following_profile)

    return render(request, "following.html", {'user_profile': user_profile, 'followings': followings_list})

User = get_user_model()


def verify_email(request, uidb64, token):
    try:
        uid = force_text(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        login(request, user)
        messages.success(request, "Your email has been verified. You can now access your account.")
        return redirect('home')  # Redirect to the feed page
    else:
        messages.error(request, "Invalid activation link.")
        return redirect('verification_failed')


def verification_failed(request):
    return render(request, 'verification_failed.html')

def update_password(request, uidb64=None, token=None):
    if uidb64 and token:
        try:
            uid = force_text(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            user = None

        if user is not None and default_token_generator.check_token(user, token):
            if request.method == 'POST':
                # Get the new password and its confirmation from the form
                new_password = request.POST.get('pass1')
                confirm_password = request.POST.get('pass2')

                if new_password == confirm_password:
                    user.set_password(new_password)
                    user.save()
                    # Update the session to reflect the change in password
                    updated_user = authenticate(request, username=user.username, password=new_password)
                    # Optionally, you can redirect to a different page or show a success message
                    if updated_user is not None:
                        # Login the user with the updated password
                        login(request, updated_user)

                        messages.success(request, "Your password has been updated successfully.")
                        return redirect('home')  # Redirect to the desired page after successful password update
                    else:
                        messages.error(request, "Failed to authenticate with the updated password.")
                        return redirect('update_password', uidb64=uidb64, token=token)  # Redirect back to the password update page
                else:
                    messages.error(request, "New password and confirm password do not match.")
                    return redirect('update_password', uidb64=uidb64, token=token)  # Redirect back to the password update page


            return render(request, 'update_password.html', {'uidb64': uidb64, 'token': token})  # Pass uidb64 and token to the template
        else:
            messages.error(request, "Invalid activation link.")
            return redirect('verification_failed')


    # Handle the case where uidb64 or token is not provided
    return redirect('verification_failed')



def send_reset_password_email(user, sender_email, password, request):
    token = default_token_generator.make_token(user)
    uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
    reset_url =  f"{request.scheme}://{request.get_host()}/update_password/{uidb64}/{token}"

    # Custom message for the email
    custom_message = (f"Hello {user.username}🤗, "
     f"you can reset your password through this link below:")

    # Render the email template with the custom message and reset URL
    message = render_to_string('reset_password.html', {
        'user': user,
        'reset_url': reset_url,
        'custom_message': custom_message,
    })

    image_paths = [
        'static/img/logo_connecty.jpg',
        'static/img/undraw_online_ad_re_ol62.jpg'
    ]

    # Send the verification email
    send_email(sender_email, password, message, user.email, subject="Email Verification", image_paths=image_paths)

def forgot_password(request):
    if request.method == 'POST':
        # Assuming your form field is named 'email'
        email = request.POST.get('email')
        try:
            user = User.objects.get(email=email)
            sender_email = 'raidasiala1@gmail.com'
            email_password = 'izqk rgzo qjqn litu'  # Replace with your email password
            send_reset_password_email(user, sender_email, email_password, request)
            return redirect('forgot_password')
        except User.DoesNotExist:
            return redirect('forgot_password')
    return render(request, 'forgot_password.html')

def error(request):
    return render(request, 'error.html')


@login_required
def sentiment_histogram(request):
    # Retrieve the current authenticated user
    user = request.user

    # Retrieve the user's posts
    user_posts = Post.objects.filter(creater=user)

    # Retrieve comments related to the user's posts
    comments = Comment.objects.filter(post__in=user_posts)

    # Extract sentiment names
    sentiments = [comment.sentiment for comment in comments]

    # Get unique sentiment names
    unique_sentiments = set(sentiments)

    # Count occurrences of each sentiment
    sentiment_counts = Counter(sentiments)

    # Create a dictionary to store counts of all sentiment types
    all_sentiment_counts = {sentiment: sentiment_counts.get(sentiment, 0) for sentiment in unique_sentiments}

    # Extract sentiment names and counts
    sentiment_names = list(all_sentiment_counts.keys())
    sentiment_counts_values = list(all_sentiment_counts.values())

    # Define colors for each sentiment
    colors = {'Positive': 'green', 'Neutral': 'yellow', 'Negative': 'red'}

    # Use non-interactive mode
    plt.ioff()

    # Plot histogram
    plt.bar(sentiment_names, sentiment_counts_values, color=[colors[s] for s in sentiment_names], alpha=0.5)
    plt.xlabel('Sentiment')
    plt.ylabel('Frequency')
    plt.title('Histogram of Sentiments')
    plt.grid(axis='y')
    plt.tight_layout()

    # Convert plot to base64 for rendering in the template
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png')
    buffer.seek(0)
    plot_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close()

    # Retrieve other necessary data for the dashboard
    follower_count = FollowersCount.objects.filter(user=user).count()
    followings_count = FollowersCount.objects.filter(follower=user).count()
    post_count = Post.objects.filter(creater=user).count()
    total_likes_count = user_posts.aggregate(total_likes=Sum('Likes'))['total_likes']
    total_comment_count = user_posts.aggregate(total_comments=Sum('comment_count'))['total_comments']

    # Pass all data to the template
    context = {
        'user_profile': user.profile,
        'follower_count': follower_count,
        'followings_count': followings_count,
        'total_likes_count': total_likes_count,
        'total_comment_count': total_comment_count,
        'post_count': post_count,
        'plot_base64': plot_base64,
        'sentiment_names': sentiment_names,
    }
    return render(request, 'dashboard.html', context)


def dashboard(request):
    return render(request, 'dashboard.html')


def post_statistics(request, post_id):
    # Get the post object
    post = get_object_or_404(Post, id=post_id)

    # Retrieve comments related to the post
    comments = Comment.objects.filter(post=post)

    # Count the number of likes for this post
    likes_count = post.Likes

    # Count the number of comments for this post
    comments_count = comments.count()

    # Extract sentiment names
    sentiments = [comment.sentiment for comment in comments]

    # Get unique sentiment names
    unique_sentiments = set(sentiments)

    # Count occurrences of each sentiment
    sentiment_counts = Counter(sentiments)

    # Create a dictionary to store counts of all sentiment types
    all_sentiment_counts = {sentiment: sentiment_counts.get(sentiment, 0) for sentiment in unique_sentiments}

    # Extract sentiment names and counts
    sentiment_names = list(all_sentiment_counts.keys())
    sentiment_counts_values = list(all_sentiment_counts.values())

    # Define colors for each sentiment
    colors = {'Positive': 'green', 'Neutral': 'yellow', 'Negative': 'red'}

    # Use non-interactive mode
    plt.ioff()

    # Plot histogram
    plt.bar(sentiment_names, sentiment_counts_values, color=[colors[s] for s in sentiment_names], alpha=0.5)
    plt.xlabel('Sentiment')
    plt.ylabel('Frequency')
    plt.title('Histogram of Sentiments for Post ID: {}'.format(post_id))
    plt.grid(axis='y')
    plt.tight_layout()

    # Convert plot to base64 for rendering in the template
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png')
    buffer.seek(0)
    plot_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close()

    context = {
        'post': post,
        'likes_count': likes_count,
        'comments_count': comments_count,
        'plot_base64': plot_base64,
        'sentiment_names': sentiment_names,
    }
    return render(request, 'statistiquespost.html', context)


@login_required
def inbox(request, username=None):
    user = request.user
    messages = Message.get_message(user=user)
    active_direct = None
    directs = None
    profile = get_object_or_404(Profile, user=user)

    if username:
        active_direct = username
        directs = Message.objects.filter(user=user, reciepient__username=username)
        directs.update(is_read=True)

        for message in messages:
            if message['user'].username == username:
                message['unread'] = 0

    context = {
        'directs': directs,
        'messages': messages,
        'active_direct': active_direct,
        'profile': profile,
    }
    return render(request, 'inbox.html', context)

@login_required
def Directs(request, username):
    user = request.user
    messages = Message.get_message(user=user)
    active_direct = username
    directs = Message.objects.filter(user=user, reciepient__username=username)
    directs.update(is_read=True)

    for message in messages:
            if message['user'].username == username:
                message['unread'] = 0
    context = {
        'directs': directs,
        'messages': messages,
        'active_direct': active_direct,
    }
    return render(request, 'inbox.html', context)



def SendDirect(request):
    from_user = request.user
    to_user_username = request.POST.get('to_user')
    body = request.POST.get('body')

    if request.method == "POST":
        to_user = User.objects.get(username=to_user_username)
        Message.sender_message(from_user, to_user, body)
        return redirect('directs', username=to_user_username)
