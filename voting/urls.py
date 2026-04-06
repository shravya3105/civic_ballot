from django.urls import path
from . import views

urlpatterns = [

    # ---------------- AUTH ----------------
    path('', views.login_page, name='login'),
    path('register/', views.register, name='register'),
    path('user_login/', views.user_login, name='user_login'),
    path('admin_login/', views.admin_login, name='admin_login'),

    # ---------------- DASHBOARD ----------------
    path('dashboard/', views.dashboard, name='dashboard'),              # USER
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),  # ADMIN
    path('election-management/', views.election_management, name='election_management'),
<<<<<<< HEAD
=======
   
    # ---------------- VOTING ----------------
    #path('voting/<int:election_id>/', views.voting_page, name='voting'),

     # ---------------- VOTER_MGT ----------------
    path('voter-management/', views.voter_mgt, name='voter_mgt'),

    # ---------------- CANDIDATE MANAGEMENT ----------------
path('add-candidate/', views.add_candidate, name='add_candidate'),
path('edit-candidate/<str:id>/', views.edit_candidate, name='edit_candidate'),
path('delete-candidate/<str:id>/', views.delete_candidate, name='delete_candidate'),
>>>>>>> deed1e812bde4ed46791dcd48b0fc4c30b7cd5c4

    # ---------------- VOTING ----------------
    path('voting/', views.voting_page, name='voting_page_all'),
    path('voting/<str:election_id>/', views.voting_page, name='voting_page'),

    # ---------------- USER RESULTS ----------------
    path('view-result/', views.view_result, name='view_result'),   # ✅ FIX ADDED

    # ---------------- ADMIN RESULTS ----------------
    path('view-votes/', views.view_votes, name='view_votes'),
    path('result-declaration/', views.declare_results, name='declare_results'),
    path('results/', views.declare_results, name='results'),

    # ---------------- VOTER MANAGEMENT ----------------
    path('voter-management/', views.voter_mgt, name='voter_mgt'),

    # ---------------- CANDIDATE MANAGEMENT ----------------
    path('add-candidate/', views.add_candidate, name='add_candidate'),
    path('edit-candidate/<str:id>/', views.edit_candidate, name='edit_candidate'),
    path('delete-candidate/<str:id>/', views.delete_candidate, name='delete_candidate'),

    # ---------------- LOGOUT ----------------
    path('logout/', views.logout_view, name='logout'),

    #-----------------View result & Result Declaration
    path('declare-results/', views.declare_results, name='declare_results'),
    path('view-votes/', views.view_votes, name='view_votes'),
    
#---------User's view result
    path('view-result/', views.view_result, name='view_result'),
    
]
