from django.shortcuts import render, redirect, get_object_or_404
from .models import Voter, Admin, Election, Candidate, Vote
import re
from django.db.models import Count
from datetime import datetime
from datetime import date
from django.http import JsonResponse

# ---------------- LOGIN PAGE ----------------
def login_page(request):
    return render(request, 'login.html')


# ---------------- REGISTER ----------------
def register(request):
    if request.method == "POST":
        name = request.POST['name']
        mobile = request.POST['mobile']
        email = request.POST['user_email']          
        password = request.POST['user_password']    
        address = request.POST['address']

        # get image
        profile_image = request.FILES.get('profile_image')

        # validations (same as before)
        if not name.replace(" ", "").isalpha():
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

        # save with image
        Voter.objects.create(
            name=name,
            mobile=mobile,
            email=email,
            password=password,
            address=address,
            profile_image=profile_image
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
from django.contrib import messages

def election_management(request):
    if 'admin_id' not in request.session:
        return redirect('login')

    action = request.GET.get('action', 'create')
    elections = Election.objects.all()

    if request.method == "POST":

        name = request.POST.get('name')
        type_ = request.POST.get('type')
        election_date = request.POST.get('date')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')

        #  Past date check
        if election_date and election_date < str(date.today()):
            messages.error(request, "Past dates are not allowed")
            return redirect(f'/election-management/?action={action}')

        # Time validation
        if start_time and end_time and start_time >= end_time:
            messages.error(request, "End time must be greater than start time")
            return redirect(f'/election-management/?action={action}')

        # ---------------- CREATE ----------------
        if 'submit' in request.POST:

            #  DUPLICATE CHECK
            if Election.objects.filter(
                date=election_date,
                start_time=start_time,
                end_time=end_time
            ).exists():
                messages.error(request, "Election already exists with same date & time!")
                return redirect('/election-management/?action=create')

            Election.objects.create(
                election_name=name,
                election_type=type_,
                date=election_date,
                start_time=start_time,
                end_time=end_time
            )

            messages.success(request, "Election created successfully!")
            return redirect('/election-management/?action=create')

        # ---------------- UPDATE ----------------
        elif 'update' in request.POST:
            eid = request.POST.get('id')
            election = Election.objects.get(election_id=eid)

            #  DUPLICATE CHECK (exclude current record)
            if Election.objects.filter(
                date=election_date,
                start_time=start_time,
                end_time=end_time
            ).exclude(election_id=eid).exists():
                messages.error(request, "Another election already exists with same date & time!")
                return redirect('/election-management/?action=edit')

            election.election_name = name
            election.election_type = type_
            election.date = election_date
            election.start_time = start_time
            election.end_time = end_time
            election.save()

            messages.success(request, "Election updated successfully!")
            return redirect('/election-management/?action=edit')

        # ---------------- DELETE ----------------
        elif 'delete_single' in request.POST:
            eid = request.POST.get('id')
            Election.objects.filter(election_id=eid).delete()

            messages.success(request, "Election deleted successfully!")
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
    voters = Voter.objects.all()

    if request.method == "POST":
        voter_id = request.POST.get('voter')
        election_id = request.POST.get('election')

        voter = Voter.objects.get(voter_id=voter_id)
        election = Election.objects.get(election_id=election_id)
        voters = Voter.objects.exclude(
            candidate__election__date=election.date
        )


        # CHECK same date restriction
        if Candidate.objects.filter(
            voter=voter,
            election__date=election.date
        ).exists():
            messages.error(request, "Candidate already exist!")
            return redirect('add_candidate')

        Candidate.objects.create(voter=voter, election=election)

        messages.success(request, "Candidate added successfully!")
        return redirect('candidate_list')

    return render(request, 'candidate_mgt/c_add.html', {
        'elections': elections,
        'voters': voters
    })

def get_candidate(request):
    election_id = request.GET.get('election_id')

    if not election_id:
        return JsonResponse([], safe=False)

    try:
        election = Election.objects.get(election_id=election_id)
    except Election.DoesNotExist:
        return JsonResponse([], safe=False)

    # Filter voters (exclude already used on same date)
    voters = Voter.objects.exclude(
        candidate__election__date=election.date
    )

    data = list(voters.values('voter_id', 'name'))

    return JsonResponse(data, safe=False)

def candidate_list(request):
    if 'admin_id' not in request.session:
        return redirect('login')

    candidates = Candidate.objects.select_related('election').all()

    return render(request, 'candidate_mgt/c_list.html', {
        'candidates': candidates
    })

def edit_candidate(request, id):
    if 'admin_id' not in request.session:
        return redirect('login')

    candidate = get_object_or_404(Candidate, candidate_id=id)
    elections = Election.objects.all()

    if request.method == "POST":
        election_id = request.POST.get('election')
        new_election = Election.objects.get(election_id=election_id)

        #  CHECK same date restriction
        if Candidate.objects.filter(
            voter=candidate.voter,
            election__date=new_election.date
        ).exclude(candidate_id=candidate.candidate_id).exists():

            messages.error(request, "Already in another election on same date!")
            return redirect('edit_candidate', id=id)

        candidate.election = new_election

        # IMAGE UPDATE
        profile_image = request.FILES.get('profile_image')
        if profile_image:
            candidate.voter.profile_image = profile_image
            candidate.voter.save()

        candidate.save()

        messages.success(request, "Candidate updated successfully!")
        return redirect('candidate_list')

    return render(request, 'candidate_mgt/c_edit.html', {
        'candidate': candidate,
        'elections': elections
    })

def delete_candidate(request, id):
    if 'admin_id' not in request.session:
        return redirect('login')

    candidate = get_object_or_404(Candidate, candidate_id=id)
    candidate.delete()
    messages.success(request, "Deleted successfully!")
    return redirect('candidate_list')

# ---------------- VOTING ----------------
def voting_page(request, election_id=None):
    if 'user_id' not in request.session:
        return redirect('login')

    elections = Election.objects.all()
    candidates = None
    election_name = None
    message = None
    has_voted = False

    if election_id:
        selected = get_object_or_404(Election, election_id=election_id)
        candidates = Candidate.objects.filter(election=selected)
        election_name = selected.election_name

        voter_id = request.session.get('user_id')
        has_voted = Vote.objects.filter(
            voter__voter_id=voter_id,
            election=selected
        ).exists()

        if request.method == "POST":
            if has_voted:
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

                has_voted = True
                message = "Vote submitted successfully!"

    return render(request, 'voting.html', {
        'elections': elections,
        'candidates': candidates,
        'election_name': election_name,
        'message': message,
        'has_voted': has_voted
    })


# ---------------- USER RESULTS ----------------
from django.shortcuts import render
from .models import Election, Candidate, Vote


from django.shortcuts import render
from .models import Election, Candidate, Vote

def view_result(request):
    elections = Election.objects.all()
    data = []

    for election in elections:
        candidates = Candidate.objects.filter(election=election)

        candidate_list = []

        for candidate in candidates:
            vote_count = Vote.objects.filter(candidate=candidate).count()

            candidate_list.append({
                'name': candidate.voter.name,
                'image': candidate.voter.profile_image,
                'votes': vote_count
            })

        # 🔥 HANDLE TIE / MULTIPLE WINNERS
        winner_list = []

        if candidate_list:
            max_votes = max(c['votes'] for c in candidate_list)

            # Get all candidates with max votes
            winner_list = [c for c in candidate_list if c['votes'] == max_votes]

        data.append({
            'election': election.election_name,
            'candidates': candidate_list,
            'winners': winner_list
        })

    return render(request, 'view_result.html', {'data': data})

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
from django.shortcuts import render
from .models import Vote, Election
from django.db.models import Count

def view_votes(request):

    elections = Election.objects.all()
    data = []

    for e in elections:
        results = Vote.objects.filter(election=e) \
            .values(
                'candidate__candidate_id',
                'candidate__voter__name',
                'candidate__voter__profile_image'
            ) \
            .annotate(total=Count('vote_id')) \
            .order_by('-total')

        candidates = []
        labels = []
        values = []

        for r in results:
            candidates.append({
                'id': r['candidate__candidate_id'],
                'name': r['candidate__voter__name'],
                'votes': r['total'],
                'image': r['candidate__voter__profile_image']
            })

            labels.append(r['candidate__candidate_id'])
            values.append(r['total'])

        # 🔥 HANDLE TIE HERE
        winners = []

        if candidates:
            max_votes = max(c['votes'] for c in candidates)
            winners = [c for c in candidates if c['votes'] == max_votes]

        data.append({
            'election': e.election_name,
            'candidates': candidates,
            'winners': winners,   # ✅ changed
            'labels': labels,
            'values': values
        })

    return render(request, 'view_votes.html', {'data': data})

# ---------------- LOGOUT ----------------
def logout_view(request):
    request.session.flush()
    return redirect('login')

#------------------- RESULT DECLARATION-------------------------------
from django.shortcuts import render
from .models import Election, Candidate, Vote


def declare_results(request):
    elections = Election.objects.all()
    data = []

    for election in elections:
        candidates = Candidate.objects.filter(election=election)

        candidate_list = []

        # 🔹 Collect candidate data
        for candidate in candidates:
            vote_count = Vote.objects.filter(candidate=candidate).count()

            candidate_list.append({
                'name': candidate.voter.name,
                'image': candidate.voter.profile_image,
                'votes': vote_count
            })

        # 🔥 HANDLE TIE (MULTIPLE WINNERS)
        winner_list = []

        if candidate_list:
            max_votes = max(c['votes'] for c in candidate_list)

            # Get all candidates having max votes
            winner_list = [
                c for c in candidate_list if c['votes'] == max_votes
            ]

        # 🔹 Append data
        data.append({
            'election': election.election_name,
            'candidates': candidate_list,
            'winners': winner_list   # ✅ IMPORTANT CHANGE
        })

    return render(request, 'declare_results.html', {'data': data})
#---------Profile--------------------------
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
