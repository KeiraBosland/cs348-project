from django.contrib import admin
from .models import Building, WaterFountain, Reviewer, Tag, FountainReview

admin.site.register(Building)
admin.site.register(WaterFountain)
admin.site.register(Reviewer)
admin.site.register(Tag)
admin.site.register(FountainReview)