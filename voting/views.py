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
        if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email):
            return render(request, "register.html", {"error": "Invalid email"})
        if len(password) < 6:
            return render(request, "register.html", {"error": "Password must be 6+ characters"})
        if Voter.objects.filter(email=email).exists():
            return render(request, "register.html", {"error": "Email already exists"})
        if Voter.objects.filter(mobile=mobile).exists():
            return render(request, "register.html", {"error": "Mobile already exists"})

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

    elections = Election.objects.all()

    return render(request, 'a_dashboard.html', {
        'total_elections': elections.count(),
        'total_voters': Voter.objects.count(),
        'total_candidates': Candidate.objects.count(),
        'total_results': Vote.objects.count(),
    })


# ---------------- ELECTION MANAGEMENT ----------------
def election_management(request):
    if 'admin_id' not in request.session:
        return redirect('login')

    action = request.GET.get('action', 'create')
    elections = Election.objects.all()
    selected_id = request.GET.get('id')

    if action == 'edit' and selected_id:
        elections = Election.objects.filter(election_id=selected_id)

    if request.method == "POST":

        if 'submit' in request.POST:
            Election.objects.create(
                election_name=request.POST.get('name'),
                election_type=request.POST.get('type'),
                start_date=request.POST.get('start_date'),
                end_date=request.POST.get('end_date')
            )
            return redirect('/election-management/?action=create')

        elif 'update' in request.POST:
            eid = request.POST.get('id')
            election = Election.objects.get(election_id=eid)

            election.election_name = request.POST.get('name')
            election.election_type = request.POST.get('type')
            election.start_date = request.POST.get('start_date')
            election.end_date = request.POST.get('end_date')
            election.save()

            return redirect('/election-management/?action=edit')

        elif 'delete_single' in request.POST:
            eid = request.POST.get('id')
            Election.objects.filter(election_id=eid).delete()
            return redirect('/election-management/?action=edit')

    return render(request, 'election_management.html', {
        'elections': elections,
        'action': action
    })


# ---------------- VOTER MANAGEMENT ----------------
def voter_mgt(request):
    if 'admin_id' not in request.session:
        return redirect('login')

    voters = Voter.objects.all()

    voter_data = []
    for v in voters:
        has_voted = Vote.objects.filter(voter=v).exists()
        voter_data.append({
            'voter': v,
            'has_voted': has_voted
        })

    return render(request, 'voter_mgt.html', {
        'voter_data': voter_data
    })


# ---------------- CANDIDATE MANAGEMENT ----------------
def add_candidate(request):
    if 'admin_id' not in request.session:
        return redirect('login')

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


def edit_candidate(request, id):
    if 'admin_id' not in request.session:
        return redirect('login')

    candidate = get_object_or_404(Candidate, candidate_id=id)
    elections = Election.objects.all()

    if request.method == "POST":
        candidate.candidate_name = request.POST.get('candidate_name')
        election_id = request.POST.get('election')
        candidate.election = Election.objects.get(election_id=election_id)
        candidate.save()
        return redirect('add_candidate')

    return render(request, 'candidate_mgt/c_edit.html', {
        'candidate': candidate,
        'elections': elections
    })


def delete_candidate(request, id):
    if 'admin_id' not in request.session:
        return redirect('login')

    candidate = get_object_or_404(Candidate, candidate_id=id)
    candidate.delete()
    return redirect('add_candidate')


# ---------------- VOTING ----------------
def voting_page(request, election_id=None):
    if 'user_id' not in request.session:
        return redirect('login')

    elections = Election.objects.all()
    candidates = None
    election_name = None
    message = None

    if election_id:
        selected = get_object_or_404(Election, election_id=election_id)
        candidates = Candidate.objects.filter(election=selected)
        election_name = selected.election_name

        voter_id = request.session.get('user_id')

        if request.method == "POST":

            already_voted = Vote.objects.filter(
                voter__voter_id=voter_id,
                election=selected
            ).exists()

            if already_voted:
                message = "You have already voted."
            else:
                voter = get_object_or_404(Voter, voter_id=voter_id)
                candidate_id = request.POST.get('candidate_id')
                candidate = get_object_or_404(Candidate, candidate_id=candidate_id)

                Vote.objects.create(
                    voter=voter,
                    election=selected,
                    candidate=candidate
                )

                message = "Vote submitted successfully!"

    return render(request, 'voting.html', {
        'elections': elections,
        'candidates': candidates,
        'election_name': election_name,
        'message': message
    })


# ---------------- USER RESULTS ----------------
def view_result(request):
    if 'user_id' not in request.session:
        return redirect('login')

    results = Vote.objects.values('candidate__candidate_name') \
        .annotate(total_votes=Count('candidate')) \
        .order_by('-total_votes')

    winner = results[0] if results else None

    return render(request, 'view_result.html', {
        'results': results,
        'winner': winner
    })


# ---------------- ADMIN RESULTS ----------------
def declare_results(request):
    if 'admin_id' not in request.session:
        return redirect('login')

    results = Vote.objects.values('candidate__candidate_name') \
        .annotate(total_votes=Count('candidate')) \
        .order_by('-total_votes')

    winner = results[0] if results else None

    return render(request, 'declare_result.html', {
        'results': results,
        'winner': winner
    })


# ---------------- VIEW VOTES ----------------
def view_votes(request):
    if 'admin_id' not in request.session:
        return redirect('login')

    results = Vote.objects.values('candidate__candidate_name') \
        .annotate(total_votes=Count('candidate'))

    total_votes = sum(r['total_votes'] for r in results)

    for r in results:
        r['percentage'] = round((r['total_votes'] / total_votes) * 100, 2) if total_votes else 0

    return render(request, 'view_votes.html', {
        'results': results,
        'total_votes': total_votes
    })


# ---------------- LOGOUT ----------------
def logout_view(request):
    request.session.flush()
    return redirect('login')

# RESULT DECLARATION
from django.db.models import Count
from .models import Election, Candidate, Vote

def declare_results(request):
    elections = Election.objects.all()
    final_results = []

    for election in elections:
        candidates = Candidate.objects.filter(election=election)

        candidate_list = []

        for candidate in candidates:
            vote_count = Vote.objects.filter(candidate=candidate).count()

            candidate_list.append({
                'candidate': candidate,
                'votes': vote_count
            })

        # find winner for this election
        winner = None
        if candidate_list:
            winner = max(candidate_list, key=lambda x: x['votes'])

        final_results.append({
            'election': election,
            'candidates': candidate_list,
            'winner': winner
        })

    return render(request, 'declare_results.html', {
        'results': final_results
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

def profile(request):
    voter_id = request.session.get('user_id')   # assuming login stores this
    if not voter_id:
        return redirect('login')

    try:
        voter = Voter.objects.get(voter_id=voter_id)
    except Voter.DoesNotExist:
        return redirect('login')

    if request.method == 'POST':
        voter.name = request.POST.get('name')
        voter.email = request.POST.get('email')
        voter.mobile = request.POST.get('mobile')
        voter.address = request.POST.get('address')
        voter.save()

        return redirect('/profile/?success=1')

    return render(request, 'settings/profile.html', {'voter': voter})

def change_password(request):
    voter_id = request.session.get('user_id')
    voter = Voter.objects.get(voter_id=voter_id)

    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')

        if voter.password == old_password:
            voter.password = new_password
            voter.save()
            return redirect('/change-password/?success=1')
        else:
            return render(request, 'settings/change_pass.html', {'error': 'Wrong old password'})

    return render(request, 'settings/change_pass.html')

def forgot_password(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        new_password = request.POST.get('new_password')

        voter = Voter.objects.filter(email=email).first()

        if voter:
            voter.password = new_password
            voter.save()
            return redirect('/forgot-password/?success=1')
        else:
            return render(request, 'settings/forgot_pass.html', {'error': 'Email not found'})

    return render(request, 'settings/forgot_pass.html')
