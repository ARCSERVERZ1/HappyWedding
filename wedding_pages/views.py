from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from .models import *
from django.db.models import F
from typing import Dict, Any
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from .models import WeddingProfile

from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from pathlib import Path

# Folder containing manage.py


def get_templates():
    BASE_DIR = Path(__file__).resolve().parent.parent

    templates_dir = BASE_DIR / "Templates"

    TEMPLATES = []

    if templates_dir.exists():
        for file in sorted(templates_dir.glob("WT_*.html")):
            display_name = file.stem[3:]  # Remove "WT_"
            print((file.name, display_name))
            TEMPLATES.append((file.name, display_name))
    return TEMPLATES




def custom_logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')

def custom_login_view(request):
    if request.user.is_authenticated:
        return redirect('manage-profiles')  # Redirect if already logged in

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)

                # Handling 'remember me' checkbox session expiry
                if not request.POST.get('remember_me'):
                    request.session.set_expiry(0)  # Browser close clears session

                next_url = request.POST.get('next')
                return redirect(next_url if next_url else 'manage-profiles')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    context = {
        'form': form,
        'next': request.GET.get('next', '')
    }
    return render(request, 'Login.html', context)


def custom_logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')

class ProfileManageView(View):
    template_name = 'manage_profiles.html'
    login_url = ''
    # List of templates passed dynamically (can be replaced with DB queries later)
    # TEMPLATES = [
    #     ('wedding_invitation.html', 'Golden-Floral'),
    #     ('wedding_invitation1.html', 'Golden'),
    #     ('simple.html', 'simple-Elegant'),
    #     ('New.html', 'New-Temp'),
    #     ('Engg-Doc.html', 'Engg-Doc'),
    #     ('Indian_blue_gold.html', 'Indian_blue_gold'),
    #     ('CS01.html', 'CS01'),
    # ]
    TEMPLATES = get_templates()
    print(TEMPLATES)


    def get(self, request):
        profiles = WeddingProfile.objects.all().order_by('-timestamp')
        return render(request, self.template_name, {
            'profiles': profiles,
            'templates': self.TEMPLATES,
        })

    def post(self, request):
        action = request.POST.get('action')

        if action == 'create':
            # Create instance first to get the generated primary key / wid
            profile = WeddingProfile.objects.create(
                username=request.POST.get('username'),
                side=request.POST.get('side'),
                bride_full_name=request.POST.get('bride_full_name'),
                groom_full_name=request.POST.get('groom_full_name'),
                wedding_date=request.POST.get('wedding_date') or None,
                address=request.POST.get('address'),
                aadhar_number=request.POST.get('aadhar_number'),
                status=request.POST.get('status', 'Active'),
                template=request.POST.get('template'),
                remarks=request.POST.get('remarks')
            )
            # Auto-generate link using f-string format and save
            profile.wedding_link = f"/render/{profile.wid}"
            profile.save()

        elif action == 'edit':
            profile_id = request.POST.get('item_id')
            profile = get_object_or_404(WeddingProfile, wid=profile_id)

            profile.username = request.POST.get('username')
            profile.side = request.POST.get('side')
            profile.bride_full_name = request.POST.get('bride_full_name')
            profile.groom_full_name = request.POST.get('groom_full_name')
            profile.wedding_date = request.POST.get('wedding_date') or None
            profile.address = request.POST.get('address')
            profile.aadhar_number = request.POST.get('aadhar_number')
            profile.status = request.POST.get('status', 'Active')
            profile.template = request.POST.get('template')
            profile.remarks = request.POST.get('remarks')

            # Ensure wedding_link is updated with f-string format
            profile.wedding_link = f"/render/{profile.wid}"
            profile.save()

        elif action == 'delete':
            profile_id = request.POST.get('item_id')
            profile = get_object_or_404(WeddingProfile, wid=profile_id)
            profile.delete()

        return redirect('manage-profiles')

def increment_site_hits(wid):
    updated = WeddingProfile.objects.filter(wid=wid).update(
        site_hits=F('site_hits') + 1
    )

    return updated > 0

def render_page(request , wid):
    wedding_profile = get_object_or_404(WeddingProfile, wid=wid)

    # Use the template from the database, or fallback to default if not specified
    template_name = wedding_profile.template if wedding_profile.template else 'wedding_invitation.html'

    increment_site_hits(wid)
    context = get_wedding_details_json(request ,wid)
    return render(request, template_name , context=context)

#
# def wedding_invitation(request):
#     # context = {
#     #     "wid": "wer-qwwe-qwedq-dd-d-we",
#     #     "page_comment":"Active",
#     #     "decorator_data": {
#     #         "bride_name": "Panisha",
#     #         "groom_name": "Sanjay",
#     #         "date": "2027-03-24",
#     #         "time": "10:14 PM",
#     #         "venue_name": "Sri Gollprolu madpam",
#     #         "venue_map": "https://maps.google.com/?q=GrandPalace",
#     #         "quotation": "May your love grow stronger every day.",
#     #         "footer_message": "We look forward to celebrating with you!",
#     #         "status": "active"
#     #     },
#     #     "events_list": [
#     #         {
#     #             "event_name": "Haldi Ceremony",
#     #             "location_link": "https://maps.google.com/?q=HaldiVenue",
#     #             "event_address": "Baswa Residence, MG Road, Bengaluru",
#     #             "date_time": "2026-11-14 09:00 AM",
#     #             "special_mentions": "Dress code: Yellow / Traditional"
#     #         },
#     #         {
#     #             "event_name": "Sangeet & Cocktail",
#     #             "location_link": "https://maps.google.com/?q=SangeetVenue",
#     #             "event_address": "The Royal Ballroom, Hotel Leela, Bengaluru",
#     #             "date_time": "2026-11-14 07:00 PM",
#     #             "special_mentions": "Get ready to dance!"
#     #         },
#     #         {
#     #             "event_name": "Wedding Ceremony",
#     #             "location_link": "https://maps.google.com/?q=GrandPalace",
#     #             "event_address": "Grand Palace Convention Center, Bengaluru",
#     #             "date_time": "2026-11-15 10:00 AM",
#     #             "special_mentions": "Muhurtham at 10:30 AM"
#     #         }
#     #     ],
#     #     "contact": {
#     #         "bride": {
#     #             "message": "For any assistance from the bride's family, reach out to us!",
#     #             "contacts": [
#     #                 {
#     #                     "name": "Ramesh Sharma",
#     #                     "relation": "Father of the Bride",
#     #                     "phone": "+91 98765 43210"
#     #                 }
#     #             ]
#     #         },
#     #         "groom": {
#     #             "message": "For queries regarding logistics and stay, contact our team.",
#     #             "contacts": [
#     #                 {
#     #                     "name": "Suresh Baswa",
#     #                     "relation": "Father of the Groom",
#     #                     "phone": "+91 91234 56789"
#     #                 }
#     #             ]
#     #         }
#     #     },
#     #     "carousel": {
#     #         "carousel_message": "Moments Before Forever",
#     #         "carousel_images": [
#     #             {
#     #                 "img_name": "Pre-wedding Shoot 1",
#     #                 "link": "https://example.com/images/slide1.jpg"
#     #             },
#     #             {
#     #                 "img_name": "Pre-wedding Shoot 2",
#     #                 "link": "https://example.com/images/slide2.jpg"
#     #             }
#     #         ]
#     #     }
#     # }
#
#     context = get_wedding_details_json(request , wid)
#     return render(request, 'wedding_invitation.html' , context=context)


def manage_wedding_page(request, wid):
    profile = get_object_or_404(WeddingProfile, wid=wid)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'delete':
            item_id = request.POST.get('item_id')
            page_config = get_object_or_404(WeddingPage, id=item_id, wid=profile)
            page_config.delete()

        elif action == 'edit':
            item_id = request.POST.get('item_id')
            page_config = get_object_or_404(WeddingPage, id=item_id, wid=profile)
            page_config.bride_name = request.POST.get('bride_name')
            page_config.groom_name = request.POST.get('groom_name')
            page_config.event_datetime = request.POST.get('event_datetime') or None
            page_config.venue_name = request.POST.get('venue_name')
            page_config.venue_address = request.POST.get('venue_address')
            page_config.venue_location = request.POST.get('venue_location')
            page_config.invite_quote = request.POST.get('invite_quote')
            page_config.footer_message = request.POST.get('footer_message')
            page_config.venue_image_path = request.POST.get('venue_image_path')
            page_config.carousel_message = request.POST.get('carousel_message')
            page_config.wedding_call = request.POST.get('wedding_call')
            page_config.status = request.POST.get('status', 'Draft')
            page_config.save()

        else:  # create new config
            WeddingPage.objects.create(
                wid=profile,
                bride_name=request.POST.get('bride_name'),
                groom_name=request.POST.get('groom_name'),
                event_datetime=request.POST.get('event_datetime') or None,
                venue_name=request.POST.get('venue_name'),
                venue_address=request.POST.get('venue_address'),
                venue_location=request.POST.get('venue_location'),
                invite_quote=request.POST.get('invite_quote'),
                footer_message=request.POST.get('footer_message'),
                venue_image_path=request.POST.get('venue_image_path'),
                carousel_message=request.POST.get('carousel_message'),
                wedding_call=request.POST.get('wedding_call'),
                status=request.POST.get('status', 'Draft')
            )

        return redirect('manage_wedding_page', wid=profile.wid)

    pages = profile.wedding_pages.all()
    return render(request, 'manage_page.html', {'profile': profile, 'pages': pages})

def manage_wedding_events(request, wid):
    profile = get_object_or_404(WeddingProfile, wid=wid)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'create':
            WeddingEvent.objects.create(
                wid=profile,
                event_name=request.POST.get('event_name'),
                event_time=request.POST.get('event_time'),
                address=request.POST.get('address'),
                loc_link=request.POST.get('loc_link'),
                order=request.POST.get('order', 0),
                special_mentions=request.POST.get('special_mentions', 0),
                status=request.POST.get('status')
            )
        elif action == 'edit':
            event_id = request.POST.get('item_id')
            event = get_object_or_404(WeddingEvent, id=event_id, wid=profile)
            event.event_name = request.POST.get('event_name')
            event.event_time = request.POST.get('event_time')
            event.address = request.POST.get('address')
            event.loc_link = request.POST.get('loc_link')
            event.order = request.POST.get('order', 0)
            event.special_mentions = request.POST.get('special_mentions', 0)
            event.status = request.POST.get('status')
            event.save()
        elif action == 'delete':
            event_id = request.POST.get('item_id')
            WeddingEvent.objects.filter(id=event_id, wid=profile).delete()

        return redirect('manage_wedding_events', wid=profile.wid)

    events = profile.events.all().order_by('order')
    return render(request, 'manage_events.html', {'profile': profile, 'events': events})


def manage_contacts(request, wid):
    profile = get_object_or_404(WeddingProfile, wid=wid)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'create':
            Contact.objects.create(
                wid=profile,
                name=request.POST.get('name'),
                relation=request.POST.get('relation'),
                phone_number=request.POST.get('phone_number'),
                side=request.POST.get('side'),
                status=request.POST.get('status')
            )
        elif action == 'edit':
            contact_id = request.POST.get('item_id')
            contact = get_object_or_404(Contact, id=contact_id, wid=profile)
            contact.name = request.POST.get('name')
            contact.relation = request.POST.get('relation')
            side = request.POST.get('side')
            contact.phone_number = request.POST.get('phone_number')
            contact.status = request.POST.get('status')
            contact.save()
        elif action == 'delete':
            contact_id = request.POST.get('item_id')
            Contact.objects.filter(id=contact_id, wid=profile).delete()

        return redirect('manage_contacts', wid=profile.wid)

    contacts = profile.contacts.all()
    return render(request, 'manage_contacts.html', {'profile': profile, 'contacts': contacts})


from django.shortcuts import render, redirect, get_object_or_404


# Make sure to import your models
# from .models import WeddingProfile, ProfileFeature, FeatureList

def manage_features(request, wid):
    profile = get_object_or_404(WeddingProfile, wid=wid)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'create':
            # Note: Because of unique_together = ("wid", "feature"),
            # this will fail if the same feature is added twice.
            ProfileFeature.objects.create(
                wid=profile,
                feature_id=request.POST.get('feature_id'),  # Capturing the ID for the ForeignKey
                parameter = request.POST.get('parameter'),
                status=request.POST.get('status')
            )

        elif action == 'edit':
            feature_uid = request.POST.get('item_id')
            profile_feature = get_object_or_404(ProfileFeature, uid=feature_uid, wid=profile)
            profile_feature.parameter = request.POST.get('parameter')
            # Updating the feature ID and status
            profile_feature.feature_id = request.POST.get('feature_id')
            profile_feature.status = request.POST.get('status')
            profile_feature.save()

        elif action == 'delete':
            feature_uid = request.POST.get('item_id')
            ProfileFeature.objects.filter(uid=feature_uid, wid=profile).delete()

        return redirect('manage_features', wid=profile.wid)

    # Fetch data for the template
    features = profile.profile_features.all()
    all_feature_types = FeatureList.objects.all()  # Needed to populate a dropdown menu in HTML

    return render(request, 'manage_features.html', {
        'profile': profile,
        'features': features,
        'all_feature_types': all_feature_types
    })


def manage_carousel(request, wid):
    profile = get_object_or_404(WeddingProfile, wid=wid)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'delete':
            # Delete single carousel image using item_id
            item_id = request.POST.get('item_id')
            item = get_object_or_404(WeddingCarousel, id=item_id, wid=profile)
            # Delete the actual file from disk if desired
            if item.image_path:
                item.image_path.delete(save=False)
            item.delete()

        elif action == 'edit':
            # Edit an existing single record targeted by ID
            item_id = request.POST.get('item_id')
            item = get_object_or_404(WeddingCarousel, id=item_id, wid=profile)

            item.image_name = request.POST.get('image_name', item.image_name)
            item.order = int(request.POST.get('order', item.order))
            item.status = request.POST.get('status', item.status)

            # If user selected a new replacement image from gallery
            if request.FILES.get('single_image'):
                if item.image_path:
                    item.image_path.delete(save=False)
                item.image_path = request.FILES.get('single_image')

            item.save()

        else:
            # CREATE MODE: Handle multiple image files uploaded from gallery
            uploaded_images = request.FILES.getlist('images')
            image_name = request.POST.get('image_name', '')
            status = request.POST.get('status', 'Active')

            if uploaded_images:
                # Find current highest order number
                last_item = WeddingCarousel.objects.filter(wid=profile).order_by('-order').first()
                current_order = (last_item.order + 1) if last_item else 1

                # Create a database record for EVERY uploaded file
                for img_file in uploaded_images:
                    WeddingCarousel.objects.create(
                        wid=profile,
                        image_name=image_name or img_file.name,
                        image_path=img_file,
                        order=current_order,
                        status=status
                    )
                    current_order += 1  # Increment order for each image

        return redirect('manage_carousel', wid=profile.wid)

    # Fetch ordered images
    carousels = profile.carousel_images.all()
    return render(request, 'manage_carousel.html', {'profile': profile, 'carousels': carousels})


def get_wedding_details_json(request , wid_input: str) -> Dict[str, Any]:
    # 1. Validate UUID format
    try:
        wid_uuid = uuid.UUID(str(wid_input))
    except (ValueError, TypeError, AttributeError):
        return {
            "wid": str(wid_input),
            "page_comment": "invalid"
        }

    # 2. Check if WeddingProfile exists
    try:
        profile = WeddingProfile.objects.get(wid=wid_uuid)
    except WeddingProfile.DoesNotExist:
        return {
            "wid": str(wid_input),
            "page_comment": "invalid"
        }

    # 3. Check if Profile is Active
    if profile.status != 'Active':
        return {
            "wid": str(profile.wid),
            "page_comment": profile.status  # Returns 'Inactive', 'Completed', etc.
        }

    # 4. Fetch recent 'Loaded' page config
    # Note: Assumes higher primary key / latest entry represents the most recent configuration
    page = profile.wedding_pages.filter(status='Loaded').order_by('-id').first()

    if not page:
        return {
            "wid": str(profile.wid),
            "page_comment": "No loaded page configuration found"
        }

    # 5. Fetch non-cancelled events (ordered by order/time)
    events = profile.events.exclude(status='Cancelled').order_by('order', 'event_time')

    # 6. Fetch active contacts & group by side
    contacts = profile.contacts.filter(status='Active')
    bride_contacts = []
    groom_contacts = []

    for item in contacts:
        contact_dict = {
            "name": item.name,
            "relation": item.relation,
            "phone": item.phone_number
        }
        if 'bride' in item.side.lower():
            bride_contacts.append(contact_dict)
        elif 'groom' in item.side.lower():
            groom_contacts.append(contact_dict)

    # 7. Fetch active carousel images
    carousel_items = profile.carousel_images.filter(status='Active').order_by('order')
    feature_settings = {}

    features = profile.profile_features.select_related("feature").all()

    for item in features:
        feature_settings[item.feature.feature_name] = {
            "status": "active" if item.status == 1 else "disabled",
            "parameter": item.parameter or ""
        }
    # 8. Assemble the JSON payload
    return {
        "wid": str(profile.wid),
        "page_comment": "Active",
        "decorator_data": {
            "bride_name": page.bride_name,
            "groom_name": page.groom_name,
            "date": page.event_datetime.strftime("%Y-%m-%d") if page.event_datetime else "",
            "time": page.event_datetime.strftime("%I:%M %p") if page.event_datetime else "",
            "venue_name": page.venue_name,
            "venue_map": page.venue_location or "",
            "quotation": page.invite_quote or "",
            "footer_message": page.footer_message or "",
            "status": page.status.lower(),
            "wedding_call":page.wedding_call,
        },
        "events_list": [
            {
                "event_name": event.event_name,
                "location_link": event.loc_link or "",
                "event_address": event.address,
                "date_time": event.event_time.strftime("%Y-%m-%d %I:%M %p") if event.event_time else "",
                # 'special_mentions' is in your target JSON, but missing in your model definition.
                "special_mentions": getattr(event, 'special_mentions', "")
            }
            for event in events
        ],
        "contact": {
            "bride": {
                "message": "For any assistance from the bride's family, reach out to us!",
                "contacts": bride_contacts
            },
            "groom": {
                "message": "For queries regarding logistics and stay, contact our team.",
                "contacts": groom_contacts
            }
        },
        "carousel": {
            "carousel_message": page.carousel_message or "",
            "carousel_images": [
                {
                    "img_name": img.image_name or "",
                    "link": request.build_absolute_uri(img.image_path.url) if img.image_path else ""

                }
                for img in carousel_items
            ]
        } ,
        "features_setting":feature_settings
    }


from django.http import JsonResponse


def get_wedding_details_view(request, wid):
    data = get_wedding_details_json(request , wid)

    if data.get("page_comment") == "invalid":
        return JsonResponse(data, status=404)

    if data.get("page_comment") != "Active":
        return JsonResponse(data, status=400)

    return JsonResponse(data, status=200)


def get_client_ip(request):
    """Helper function to extract user PIN / IP address."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def manage_memory_wall(request, wid):
    profile = get_object_or_404(WeddingProfile, wid=wid)
    print("rrquest for memory wall")
    if request.method == 'POST':
        # Retrieve data from POST request (JSON or standard form-data)
        username = request.POST.get('username', 'Anonymous')
        side = request.POST.get('side', 'Other')
        message = request.POST.get('message', '')
        latitude = request.POST.get('latitude') or None
        longitude = request.POST.get('longitude') or None

        # Capture PIN / IP Address
        ip_address =  get_client_ip(request)

        if not message:
            return JsonResponse({'status': 'error', 'message': 'Message cannot be empty.'}, status=400)

        # Save to database
        WeddingMemoryWall.objects.create(
            wid=profile,
            username=username,
            side=side,
            ip_address=ip_address,
            message=message,
            latitude=latitude,
            longitude=longitude,
            status="Active"
        )

        return JsonResponse({'status': 'success', 'message': 'Memory saved successfully!'})

    return JsonResponse({'status': 'error', 'message': 'Invalid request method.'}, status=405)