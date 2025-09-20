from django.urls import path,include
from . import views
from django.urls import path, reverse_lazy
from django.views.generic.base import RedirectView

from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', RedirectView.as_view(url=reverse_lazy('signin')), name='signin'),
    path('signin/', views.signin, name="signin"),
    path('home/', views.home, name="home"),
    path('signup/', views.signup, name="signup"),
    path('signout/', views.signout, name="signout"),
    path('verify/<str:uidb64>/<str:token>/', views.verify_email, name='verify_email'),
    path('verification_failed/', views.verification_failed, name='verification_failed'),
    path('update_password/<str:uidb64>/<str:token>/', views.update_password, name='update_password'),
    path('forgot_password/', views.forgot_password, name='forgot_password'),
    path('error/', views.error, name='error'),
    path('search/', views.UserSearch, name="search-users"),
    # path('profile/', views.profile, name="profile"),
    path('profile/<str:username>/', views.profile, name="profile"),
    path('add_catching_up/', views.create_rattrapage, name="rattrapage"),
    path('add_question/', views.create_question, name="question"),
    path('add_answer/<int:question_id>', views.add_answer, name='add_answer'),
    path('add_cours/', views.add_cours, name="add_cours"),
    path('list_cours/', views.list_cours, name="list_cours"),
    path('cours/<str:username>/', views.list_cours, name='list_teacher_cours'),
    path('cour/delete/<int:cour_id>/', views.delete_cour, name="deletecour"),
    path('add_cour_comment/<int:cour_id>/', views.add_cour_comment, name='add_cour_comment'),
    path('cour/edit/<int:cour_id>/', views.up_cour, name="up_cour"),
    path('cour/edit/editcour/<int:cour_id>/', views.edit_cour, name="editcour"),
    path('reels/', views.reels, name='reels'),
    path('createpost/', views.create_post, name="createpost"),
    path('post/edit/<int:post_id>/', views.edit, name="edit"),
    path('post/edit/editpost/<int:post_id>/', views.edit_post, name="editpost"),
    path('post/delete/<int:post_id>/', views.delete_post, name="deletepost"),
    # path('<username>/follow/<option>',  views.follow, name="follow"),
    path('profile/<str:username>/Followers_count/', views.Followers_count, name="Followers_count"),
    path('profile/<str:username>/followings_list/', views.followings_list, name="followings_list"),
    path('profile/<str:username>/followers_list/', views.followers_list, name="followers_list"),
    path('like/<int:post_id>', views.like, name="like"),
    path('likes/', views.likes, name='likes'),
    path('post/<int:post_id>/likes/', views.post_likes, name='post_likes'),
    path('share/<int:post_id>/', views.share_post, name='share_post'),
    path('edit_profile/', views.edit_profile, name='edit_profile'),
    path('confirm_delete_account/', views.confirm_delete_account, name='confirm_delete_account'),
    path('delete-account/', views.delete_account, name='delete_account'),
    path('add_comment/<int:post_id>', views.add_comment, name='add_comment'),
    path('comments-on-posts/', views.comments_on_posts, name='comments_on_posts'),
    path('post/<int:post_id>/comment/edit/editcomment/<int:comment_id>/', views.update_comment, name="update_comment"),
    path('comment/delete/<int:comment_id>/', views.delete_comment, name="deletecomment"),
    path('saves/', views.saves, name='saves'),
    path('save_post/<int:id>/', views.save_post, name='save_post'),
    path('get_saved_posts/', views.get_saved_posts, name='get_saved_posts'),
    path('unsave_post/<int:id>/', views.unsave_post, name='unsave_post'),
    path('dashboard/', views.sentiment_histogram, name='dashboard'),
    path('post/<int:post_id>/statistics/', views.post_statistics, name='post_statistics'),
    path('inbox/', views.inbox, name="inbox"),
    path('direct/<username>', views.Directs, name="directs"),
    path('send/', views.SendDirect, name="send-directs"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)