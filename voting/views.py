from django.shortcuts import render, redirect, get_object_or_404
from .models import Voter, Admin, Election, Candidate, Vote
import re
from django.db.models import Count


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

from django.shortcuts import render, redirect
from .models import Election

def election_management(request):
    action = request.GET.get('action')

    # 🔹 CREATE
    if request.method == "POST" and action == "create":
        Election.objects.create(
            election_name=request.POST['name'],
            election_type=request.POST['type'],
            start_date=request.POST['start_date'],
            end_date=request.POST['end_date']
        )
        # ✅ stay on create page
        return redirect('/election-management/?action=create')

    # 🔹 UPDATE
    if request.method == "POST" and action == "edit":
        election = Election.objects.get(election_id=request.POST['id'])

        election.election_name = request.POST['name']
        election.election_type = request.POST['type']
        election.start_date = request.POST['start_date']
        election.end_date = request.POST['end_date']

        election.save()

        return redirect('/election-management/?action=edit')

    # 🔹 FETCH DATA
    elections = Election.objects.all()

    return render(request, 'election_management.html', {
        'action': action if action else 'create',  # ✅ default page = create
        'elections': elections
    })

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

# RESULT DECLARATION
def declare_results(request):
    results = Vote.objects.values('candidate__candidate_name')\
        .annotate(total_votes=Count('candidate'))\
        .order_by('-total_votes')

    winner = results[0] if results else None

    return render(request, 'declare_results.html', {
        'results': results,
        'winner': winner
    })
#vote
def view_votes(request):
    votes = Vote.objects.select_related('candidate').all()

    # Statistics
    results = Vote.objects.values('candidate__candidate_name')\
        .annotate(total_votes=Count('candidate'))

    total_votes = sum(r['total_votes'] for r in results)

    for r in results:
        if total_votes > 0:
            r['percentage'] = round((r['total_votes'] / total_votes) * 100, 2)
        else:
            r['percentage'] = 0

    return render(request, 'view_votes.html', {
        'votes': votes,
        'results': results,
        'total_votes': total_votes
    })
#------user view vote-------------
def view_result(request):
    results = Vote.objects.values('candidate__candidate_name') \
        .annotate(total_votes=Count('id'))

    # ✅ total voters (overall count)
    total_voters = Vote.objects.count()

    return render(request, 'view_result.html', {
        'results': results,
        'total_voters': total_voters
    })
# ---------- VOTER_MGT ----------------
def voter_mgt(request):
    voters = Voter.objects.all()
    return render(request, 'voter_mgt.html', {'voters': voters})

    # ---------------- CANDIDATE MANAGEMENT ----------------

# View + Add Candidate
def add_candidate(request):
    elections = Election.objects.all()
    candidates = Candidate.objects.select_related('election').all()

    if request.method == "POST":
        name = request.POST.get('candidate_name')
        election_id = request.POST.get('election')

        election = Election.objects.get(election_id=election_id)

        Candidate.objects.create(
            candidate_name=name,
            election=election
        )

        return redirect('add_candidate')

    return render(request, 'candidate_mgt/c_add.html', {
        'candidates': candidates,
        'elections': elections
    })


# Edit Candidate
def edit_candidate(request, id):
    candidate = get_object_or_404(Candidate, candidate_id=id)
    elections = Election.objects.all()

    if request.method == "POST":
        candidate.candidate_name = request.POST.get('candidate_name')
        candidate.election_name = request.POST.get('election_name')
        election_id = request.POST.get('election')

        candidate.election = Election.objects.get(election_id=election_id)
        candidate.save()

        return redirect('add_candidate')

    return render(request, 'candidate_mgt/c_edit.html', {
        'candidate': candidate,
        'elections': elections
    })


# Delete Candidate
def delete_candidate(request, id):
    candidate = get_object_or_404(Candidate, candidate_id=id)
    candidate.delete()
    return redirect('add_candidate')
