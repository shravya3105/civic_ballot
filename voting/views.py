from django.shortcuts import render, redirect, get_object_or_404
from .models import Voter, Admin, Election, Candidate, Vote
import re


# ---------------- LOGIN PAGE ----------------
def login_page(request):
    return render(request, 'login.html')


# ---------------- REGISTER ----------------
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
            return render(request, "register.html", {"error": "Mobile already registered"})

        Voter.objects.create(
            name=name,
            mobile=mobile,
            email=email,
            password=password,
            address=address
        )

        return render(request, "register.html", {"success": "Registered Successfully"})

    return render(request, "register.html")


# ---------------- USER LOGIN ----------------
def user_login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = Voter.objects.filter(email=email, password=password).first()

        if user:
            request.session['user_id'] = user.voter_id
            request.session['user_name'] = user.name
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid User Login'})

    return redirect('login')


# ---------------- USER DASHBOARD ----------------
def dashboard(request):
    if 'user_id' not in request.session:
        return redirect('login')

    elections = Election.objects.all()
    return render(request, 'dashboard.html', {'elections': elections})


# ---------------- ADMIN LOGIN ----------------
def admin_login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        admin = Admin.objects.filter(email=email, password=password).first()

        if admin:
            request.session['admin_id'] = admin.admin_id
            return redirect('admin_dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid Admin Login'})

    return render(request, 'login.html')


# ---------------- ADMIN DASHBOARD ----------------
def admin_dashboard(request):
    if 'admin_id' not in request.session:
        return redirect('login')

    return render(request, 'a_dashboard.html')


# ---------------- CREATE ELECTION ----------------
def create_election(request):
    if request.method == "POST":
        Election.objects.create(
            election_name=request.POST['election_name'],
            election_type=request.POST['election_type'],
            start_date=request.POST['start_date'],
            end_date=request.POST['end_date']
        )
        return redirect('create_election')

    elections = Election.objects.all()
    return render(request, 'create_election.html', {'elections': elections})


# ---------------- EDIT ELECTION ----------------
def edit_election(request, id):
    election = get_object_or_404(Election, election_id=id)

    if request.method == "POST":
        election.election_name = request.POST.get('election_name')
        election.election_type = request.POST.get('election_type')
        election.start_date = request.POST.get('start_date')
        election.end_date = request.POST.get('end_date')
        election.save()

        return redirect('edit_election_list')

    return render(request, 'edit_election.html', {'election': election})


# ---------------- EDIT ELECTION LIST (NEW ADDITION) ----------------
def edit_election_list(request):
    elections = Election.objects.all()
    return render(request, 'edit_election_list.html', {'elections': elections})


# ---------------- VOTING PAGE ----------------
def voting_page(request, election_id):
    if 'user_id' not in request.session:
        return redirect('login')

    voter = Voter.objects.get(voter_id=request.session['user_id'])
    election = get_object_or_404(Election, election_id=election_id)
    candidates = Candidate.objects.filter(election=election)

    if Vote.objects.filter(voter=voter, election=election).exists():
        return render(request, 'voting.html', {
            'error': "You already voted!",
            'candidates': candidates,
            'election': election
        })

    return render(request, 'voting.html', {
        'candidates': candidates,
        'election': election
    })


# ---------------- CAST VOTE ----------------
def cast_vote(request):
    if request.method == "POST":
        voter = Voter.objects.get(voter_id=request.session['user_id'])
        candidate_id = request.POST['candidate_id']

        candidate = Candidate.objects.get(candidate_id=candidate_id)
        election = candidate.election

        if Vote.objects.filter(voter=voter, election=election).exists():
            return render(request, 'voting.html', {'error': "Already voted!"})

        Vote.objects.create(
            voter=voter,
            candidate=candidate,
            election=election
        )

        return redirect('results')


# ---------------- RESULTS ----------------
def results_page(request):
    candidates = Candidate.objects.all()

    results = []
    for c in candidates:
        count = Vote.objects.filter(candidate=c).count()
        results.append({
            'name': c.candidate_name,
            'position': c.election.election_name,   # FIXED
            'votes': count
        })

    return render(request, 'results.html', {'results': results})


# ---------------- LOGOUT ----------------
def logout_view(request):
    request.session.flush()
    return redirect('login')