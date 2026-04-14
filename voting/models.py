from django.db import models


# ---------------- VOTER ----------------
class Voter(models.Model):
    voter_id = models.CharField(max_length=10, primary_key=True, blank=True)
    name = models.CharField(max_length=30)
    mobile = models.CharField(max_length=10)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=50)
    address = models.CharField(max_length=100)
    voter_status = models.IntegerField(default=0)
    profile_image = models.ImageField(upload_to='voters/', null=True, blank=True)

    class Meta:
        db_table = 'voter'

    def save(self, *args, **kwargs):
        if not self.voter_id:
            last = Voter.objects.order_by('-voter_id').first()

            if last and last.voter_id.startswith("V"):
                number = int(last.voter_id[1:]) + 1
            else:
                number = 1001

            self.voter_id = f"V{number}"

        super().save(*args, **kwargs)

    def __str__(self):
        return self.voter_id


# ---------------- ADMIN ----------------
class Admin(models.Model):
    admin_id = models.AutoField(primary_key=True)
    admin_name = models.CharField(max_length=30)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=50)

    class Meta:
        db_table = 'admin'

    def __str__(self):
        return self.admin_name


# ---------------- ELECTION ----------------
class Election(models.Model):
    election_id = models.CharField(primary_key=True, max_length=10, blank=True)
    election_name = models.CharField(max_length=100)
    election_type = models.CharField(max_length=50, default="General")

    # ✅ UPDATED FIELDS
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        db_table = 'election'

    def save(self, *args, **kwargs):
        if not self.election_id:
            last = Election.objects.order_by('-election_id').first()

            if last and last.election_id.startswith("E"):
                number = int(last.election_id[1:]) + 1
            else:
                number = 1001

            self.election_id = f"E{number}"

        super().save(*args, **kwargs)

    def __str__(self):
        return self.election_name


# ---------------- CANDIDATE ----------------
class Candidate(models.Model):
    candidate_id = models.CharField(primary_key=True, max_length=10, blank=True)
    candidate_name = models.CharField(max_length=100)
    election = models.ForeignKey(Election, on_delete=models.CASCADE)

    image = models.ImageField(upload_to='candidates/', null=True, blank=True) #----add photos

    class Meta:
        db_table = 'candidate'

    def save(self, *args, **kwargs):
        if not self.candidate_id:
            last = Candidate.objects.order_by('-candidate_id').first()

            if last and last.candidate_id.startswith("CAN"):
                number = int(last.candidate_id[3:]) + 1
            else:
                number = 1001

            self.candidate_id = f"CAN{number}"

        super().save(*args, **kwargs)

    def __str__(self):
        return self.candidate_name


# ---------------- VOTE ----------------
class Vote(models.Model):
    vote_id = models.AutoField(primary_key=True)  # ✅ will be 1001+
    voter = models.ForeignKey(Voter, on_delete=models.CASCADE)  # ✅ stores V1001
    election = models.ForeignKey(Election, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    vote_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'vote'
        unique_together = ('voter', 'election')  # ✅ prevent duplicate voting

    def __str__(self):
        return f"{self.voter.voter_id} voted for {self.candidate.candidate_name}"