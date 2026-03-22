from django.db import models



class Voter(models.Model):
    voter_id = models.CharField(max_length=10, unique=True, blank=True)
    name = models.CharField(max_length=30)
    mobile = models.CharField(max_length=10)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=50)
    address = models.CharField(max_length=100)
    voter_status = models.IntegerField(default=0)

    class Meta:
        db_table = 'voter'

    def save(self, *args, **kwargs):
        if not self.voter_id:
            last = Voter.objects.order_by('-id').first()

            if last and last.voter_id and last.voter_id.startswith("V"):
                number = int(last.voter_id[1:]) + 1
            else:
                number = 1001

            self.voter_id = f"V{number}"

        super().save(*args, **kwargs)


class Admin(models.Model):
    admin_id = models.AutoField(primary_key=True)
    admin_name = models.CharField(max_length=30)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=50)

    class Meta:
        db_table = 'admin'



class Election(models.Model):
    election_id = models.AutoField(primary_key=True)
    election_name = models.CharField(max_length=100)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()

    class Meta:
        db_table = 'election'



class Candidate(models.Model):
    candidate_id = models.AutoField(primary_key=True)
    candidate_name = models.CharField(max_length=100)
    election_name = models.CharField(max_length=100)
    election = models.ForeignKey(Election, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = 'candidate'



class Vote(models.Model):
    vote_id = models.AutoField(primary_key=True)

    voter = models.ForeignKey(Voter, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    election = models.ForeignKey(Election, on_delete=models.CASCADE, null=True, blank=True)

    vote_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'vote'