from django.urls import path
from . import views

urlpatterns = [

    # ---------------- AUTH ----------------
    path('', views.login_page, name='login'),
    path('register/', views.register, name='register'),
    path('user_login/', views.user_login, name='user_login'),
    path('admin_login/', views.admin_login, name='admin_login'),

    # ---------------- DASHBOARD ----------------
    path('dashboard/', views.dashboard, name='dashboard'),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('election-management/', views.election_management, name='election_management'),

    # ---------------- VOTING ----------------
    path('voting/', views.voting_page, name='voting_page_all'),
    path('voting/<str:election_id>/', views.voting_page, name='voting_page'),

    # ---------------- USER RESULTS ----------------
    path('view-result/', views.view_result, name='view_result'),

    # ---------------- ADMIN RESULTS ----------------
    path('view-votes/', views.view_votes, name='view_votes'),
    path('result-declaration/', views.declare_results, name='declare_results'),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # ---------------- VOTER MANAGEMENT ----------------
    path('voter-management/', views.voter_mgt, name='voter_mgt'),

    # ---------------- CANDIDATE MANAGEMENT ----------------
    path('add-candidate/', views.add_candidate, name='add_candidate'),
    path('candidate-list/', views.candidate_list, name='candidate_list'),
    path('edit-candidate/<str:id>/', views.edit_candidate, name='edit_candidate'),
    path('delete-candidate/<str:id>/', views.delete_candidate, name='delete_candidate'),
    path('get-candidate/', views.get_candidate, name='get_candidate'),

    # ---------------- LOGOUT ----------------
    path('logout/', views.logout_view, name='logout'),

#--setting-----    
     path('profile/', views.profile, name='profile'),
    path('change-password/', views.change_password, name='change_password'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),

]

