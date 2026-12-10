from django.db import models

class Building(models.Model):
    BUILDING_TYPES = [
        ('ACADEMIC', 'Academic'),
        ('LIBRARY', 'Library'),
        ('DINING', 'Dining / Food'),
        ('RESIDENCE', 'Residence Hall'),
        ('ATHLETIC', 'Athletic / Rec'),
        ('OTHER', 'Other / Student Union'),
    ]

    building_code = models.CharField(max_length=10, primary_key=True)  # ex: 'WALC', 'LWSN', 'MSEE'
    name = models.CharField(max_length=100)
    building_type = models.CharField(max_length=20, choices=BUILDING_TYPES, default='ACADEMIC')

    def __str__(self):
        return f"{self.building_code} - {self.name} ({self.get_building_type_display()})"


class WaterFountain(models.Model):
    FOUNTAIN_TYPES = [
        ('ELKAY_EZH2O', 'Elkay ezH2O (Modern Bottle Filler)'),
        ('OASIS', 'Oasis Standard Chilled'),
        ('PORCELAIN', 'Vintage Porcelain / Wall-Mounted'),
        ('HALSEY_TAYLOR', 'Halsey Taylor Stainless Trough'),
        ('OTHER', 'Other / Unidentified'),
    ]

    building = models.ForeignKey(Building, on_delete=models.CASCADE)
    floor_number = models.IntegerField()
    location_description = models.CharField(max_length=200)  # ex: 'Across from B158'
    fountain_type = models.CharField(max_length=30, choices=FOUNTAIN_TYPES, default='ELKAY_EZH2O')
    has_bottle_filler = models.BooleanField(default=True)

    class Meta:
        indexes = [
            # compound filtering like building + floor and fountain lookups
            models.Index(fields=['building', 'floor_number'], name='idx_fountain_bldg_floor'),
        ]

    def __str__(self):
        return f"{self.building.building_code} Fl {self.floor_number} - {self.get_fountain_type_display()} ({self.location_description})"


class Reviewer(models.Model):
    purdue_username = models.CharField(max_length=50, unique=True)
    grad_year = models.IntegerField(default=2027)

    def __str__(self):
        return self.purdue_username


class Tag(models.Model):
    tag_name = models.CharField(max_length=50)  # ex: 'Ice Cold', 'Low Pressure'

    def __str__(self):
        return self.tag_name


class FountainReview(models.Model):
    FILTER_CHOICES = [
        ('GREEN', 'Green (Good)'),
        ('YELLOW', 'Yellow (Needs Replacement)'),
        ('RED', 'Red (Danger)'),
    ]

    fountain = models.ForeignKey(WaterFountain, on_delete=models.CASCADE)
    reviewer = models.ForeignKey(Reviewer, on_delete=models.CASCADE)
    chill_rating = models.IntegerField()  # 1 to 5
    taste_rating = models.IntegerField()  # 1 to 5
    filter_status = models.CharField(max_length=10, choices=FILTER_CHOICES, default='GREEN')
    review_text = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    tags = models.ManyToManyField(Tag, blank=True)

    class Meta:
        indexes = [
            # filtering on date for a user looking at their own reviews
            models.Index(fields=['reviewer', '-created_at'], name='idx_review_user_date'),
            # sorting by chill rating
            models.Index(fields=['-chill_rating'], name='idx_review_chill_desc'),
            # sorting by filter status, finding all "red" fountains
            models.Index(fields=['filter_status'], name='idx_review_filter_status'),
        ]

    def __str__(self):
        return f"Review for {self.fountain} by {self.reviewer}"