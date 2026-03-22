from django.shortcuts import render, redirect
from .models import Voter, Admin
import re


# LOGIN PAGE
def login_page(request):
    return render(request, 'login.html')



def register(request):
    if request.method == "POST":

        name = request.POST['name']
        mobile = request.POST['mobile']
        email = request.POST['email']
        password = request.POST['password']
        address = request.POST['address']


        if not name.isalpha():
            return render(request, "register.html", {"error": "Name must contain only letters"})

        if not mobile.isdigit() or len(mobile) != 10:
            return render(request, "register.html", {"error": "Mobile must be 10 digits"})

        email_pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not re.match(email_pattern, email):
            return render(request, "register.html", {"error": "Invalid email format"})

        if len(password) < 6:
            return render(request, "register.html", {"error": "Password must be at least 6 characters"})

    

        if Voter.objects.filter(email=email).exists():
            return render(request, "register.html", {"error": "Email already registered"})

        if Voter.objects.filter(mobile=mobile).exists():
            return render(request, "register.html", {"error": "Mobile number already registered"})

    

        voter = Voter(
            name=name,
            mobile=mobile,
            email=email,
            password=password,
            address=address
        )
        voter.save()

        return render(request, "register.html", {"success": "Registered Successfully"})

    return render(request, "register.html")

# USER LOGIN
def user_login(request):
    if request.method == "POST":
        email = request.POST['email']
        password = request.POST['password']

        user = Voter.objects.filter(email=email, password=password).first()

        if user:
            
            request.session['user_id'] = user.voter_id
            request.session['user_name'] = user.name

            return redirect('dashboard')

        else:
            return render(request, 'login.html', {'error': 'Invalid User Login'})

    return redirect('login')


# USER DASHBOARD
def dashboard(request):
    if 'user_id' not in request.session:
        return redirect('login')

    return render(request, 'dashboard.html')


# ADMIN LOGIN
def admin_login(request):
    if request.method == "POST":
        email = request.POST['email']
        password = request.POST['password']

        admin = Admin.objects.filter(email=email, password=password).first()

        if admin:
            return render(request, 'a_dashboard.html')
        else:
            return render(request, 'login.html', {'error': 'Invalid Admin Login'})

    return redirect('login')


# LOGOUT
def logout_user(request):
    request.session.flush()
    return redirect('login')