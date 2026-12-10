from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from django.db.models import Avg, Count, Q
from .models import FountainReview, Reviewer, WaterFountain, Building
from .forms import FountainReviewForm


def review_list(request):
    current_user = request.GET.get('user') or request.session.get('current_user', 'kbosland')

    if request.method == 'POST':
        form = FountainReviewForm(request.POST)
        if form.is_valid():
            # creates a transaction
            with transaction.atomic():
                username = form.cleaned_data['purdue_username'].strip().lower()
                request.session['current_user'] = username

                reviewer, _ = Reviewer.objects.get_or_create(
                    purdue_username=username,
                    defaults={'grad_year': 2027}
                )

                building = form.cleaned_data['building']
                floor = form.cleaned_data['floor_number']
                loc_desc = form.cleaned_data['location_description'].strip()
                f_type = form.cleaned_data['fountain_type']

                #concurrency locking
                fountain, _ = WaterFountain.objects.select_for_update().get_or_create(
                    building=building,
                    floor_number=floor,
                    location_description=loc_desc,
                    defaults={'fountain_type': f_type}
                )

                review = form.save(commit=False)
                review.reviewer = reviewer
                review.fountain = fountain
                review.save()
                form.save_m2m()

            return redirect(f"/?user={username}")
    else:
        form = FountainReviewForm(initial={'purdue_username': current_user})

    # only show reviews written by the user
    my_reviews = (
        FountainReview.objects
        .filter(reviewer__purdue_username=current_user)
        .select_related('fountain', 'fountain__building', 'reviewer')
        .prefetch_related('tags')
        .order_by('-created_at')
    )

    return render(request, 'fountains/review_list.html', {
        'form': form,
        'my_reviews': my_reviews,
        'current_user': current_user,
    })


def review_edit(request, pk):
    review = get_object_or_404(FountainReview, pk=pk)
    if request.method == 'POST':
        form = FountainReviewForm(request.POST, instance=review)
        if form.is_valid():
            #creates a transaction
            with transaction.atomic():
                username = form.cleaned_data['purdue_username'].strip().lower()
                reviewer, _ = Reviewer.objects.get_or_create(
                    purdue_username=username,
                    defaults={'grad_year': 2027}
                )

                building = form.cleaned_data['building']
                floor = form.cleaned_data['floor_number']
                loc_desc = form.cleaned_data['location_description'].strip()
                f_type = form.cleaned_data['fountain_type']

                fountain, _ = WaterFountain.objects.select_for_update().get_or_create(
                    building=building,
                    floor_number=floor,
                    location_description=loc_desc,
                    defaults={'fountain_type': f_type}
                )

                review = form.save(commit=False)
                review.reviewer = reviewer
                review.fountain = fountain
                review.save()
                form.save_m2m()

            return redirect('review_list')
    else:
        form = FountainReviewForm(instance=review)

    return render(request, 'fountains/review_edit.html', {'form': form, 'review': review})


def review_delete(request, pk):
    review = get_object_or_404(FountainReview, pk=pk)
    if request.method == 'POST':
        #creates a transaction
        with transaction.atomic():
            review.delete()
        return redirect('review_list')
    return render(request, 'fountains/review_confirm_delete.html', {'review': review})


def fountain_report(request):
    reviews = FountainReview.objects.select_related('fountain', 'fountain__building', 'reviewer').all()

    building_code = request.GET.get('building', '')
    floor = request.GET.get('floor', '')
    sort_by = request.GET.get('sort_by', 'newest')

    # applies filters 
    if building_code:
        reviews = reviews.filter(fountain__building__building_code=building_code)
    if floor != '':
        reviews = reviews.filter(fountain__floor_number=floor)

    # applies sorting
    sort_options = {
        'newest': '-created_at',
        'oldest': 'created_at',
        'chill_high': '-chill_rating',
        'chill_low': 'chill_rating',
        'taste_high': '-taste_rating',
        'taste_low': 'taste_rating',
        'floor': 'fountain__floor_number',
    }
    order_field = sort_options.get(sort_by, '-created_at')
    reviews = reviews.order_by(order_field)

    stats = reviews.aggregate(
        total_reviews=Count('id'),
        avg_chill=Avg('chill_rating'),
        avg_taste=Avg('taste_rating'),
        red_count=Count('id', filter=Q(filter_status='RED')),
    )

    total = stats['total_reviews'] or 0
    red = stats['red_count'] or 0
    stats['red_pct'] = round((red / total) * 100, 1) if total > 0 else 0.0

    buildings = Building.objects.all().order_by('building_code')

    floors = (
        WaterFountain.objects
        .values_list('floor_number', flat=True)
        .distinct()
        .order_by('floor_number')
    )

    context = {
        'reviews': reviews,
        'stats': stats,
        'buildings': buildings,
        'floors': floors,
        'selected_building': building_code,
        'selected_floor': floor,
        'selected_sort': sort_by,
    }
    return render(request, 'fountains/report.html', context)