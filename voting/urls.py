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

    # ---------------- ELECTION MANAGEMENT ----------------
    path('create_election/', views.create_election, name='create_election'),
path('edit_election/<int:id>/', views.edit_election, name='edit_election'),

    # ---------------- VOTING ----------------
    path('voting/<int:election_id>/', views.voting_page, name='voting'),

    # ---------------- RESULTS ----------------
    path('results/', views.results_page, name='results'),

    # ---------------- LOGOUT ----------------
    path('logout/', views.logout_view, name='logout'),
]