from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from .models import *
from django.contrib import messages
from django.core.exceptions import ObjectDoesNotExist
from django.contrib.auth import logout
from django.urls import reverse
import requests
from datetime import timedelta
from django.utils import timezone
# Create your views here.

def index(request):
    return render(request,'index.html')

def user_register(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        place = request.POST.get('place')
        password = request.POST.get('password')
        cpassword = request.POST.get('cpassword')
        proof = request.FILES.get('proof')

        # Check if email or phone already exists
        if User_Register.objects.filter(email=email).exists():
            txt = """<script>alert("Email is already registered. Please use a different email.");window.history.back();</script>"""
            return HttpResponse(txt)
        
        if User_Register.objects.filter(phone=phone).exists():
            txt = """<script>alert("Phone number is already registered. Please use a different phone number.");window.history.back();</script>"""
            return HttpResponse(txt)

        # Check if passwords match
        if password == cpassword:
            # Save the new user
            User_Register(name=name, email=email, password=password, phone=phone, place=place, proof=proof).save()
            txt = """<script>alert("Registration successful.");window.location='/login/';</script>"""
            return HttpResponse(txt)
        else:
            # Handle password mismatch
            txt = """<script>alert("Passwords do not match. Please try again.");window.history.back();</script>"""
            return HttpResponse(txt)

    return render(request, 'user/user_register.html')

def login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        # Check for different user types
        user = User_Register.objects.filter(email=email, password=password,is_active=True).first()
        hostel = Hostel.objects.filter(email=email, password=password,is_active=True).first()

        if user:
            request.session['id'] = user.id
            request.session['role'] = 'user'

            hostel_id = user.hostel_id  # Get hostel_id
            booking = RoomBooking.objects.filter(
                user=user.id, 
                hostel_id=hostel_id,
                status='accepted'  # Ensure we get only approved bookings
            ).exclude(status='Vacated').order_by('-booking_date').first()


            return render(request, 'userindex.html', {'bookings': booking, 'hostel_id': hostel_id})
        
        elif hostel:
            request.session['id'] = hostel.id
            request.session['role'] = 'hostel'
            txt = """<script>alert('Login successful!'); window.location='/hostelindex/';</script>"""
            return HttpResponse(txt)

        elif email =='admin@gmail.com' and password == 'admin':
            request.session['role'] = 'admin'
            txt = """<script>alert('Login successful!'); window.location='/adminindex/';</script>"""
            return HttpResponse(txt)

        # Failed login
        txt = """<script>alert('Invalid credentials, please try again!'); window.location='';</script>"""
        return HttpResponse(txt)

    return render(request, 'login.html')




from django.shortcuts import render
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from .models import RoomBooking, UserNotification, User_Register

def userindex(request):
    user_id = request.session.get('id')

    if not user_id:
        return redirect('login')

    user = get_object_or_404(User_Register, id=user_id)

    active_booking = RoomBooking.objects.filter(
        user=user,
        status="Confirmed"
    ).order_by('-booking_date').first()

    context = {
        'user': user,
        'active_booking': active_booking,
    }

    return render(request, 'userindex.html', context)

def mark_notification_as_read(request, notification_id):
    notification = get_object_or_404(UserNotification, id=notification_id)
    notification.is_read = True
    notification.save()
    return redirect('user_view_notifications')

def user_profile_manage(request):
    user_id=request.session.get('id')
    print("User ID:", user_id)
    user=User_Register.objects.get(id=user_id)
    if request.method=='POST':
        user.name=request.POST.get('name')
        user.email=request.POST.get('email')
        user.phone=request.POST.get('phone')
        user.place=request.POST.get('place')
        user.password=request.POST.get('password')
        user.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('user_profile_manage')  
    return render(request,'user/user_profile_manage.html',{'user':user})

from django.db.models import Avg

def user_view_hostel(request):
    hostels = Hostel.objects.filter(is_active=True)

    for hostel in hostels:
        avg_rating = UserFeedback.objects.filter(hostel=hostel).aggregate(Avg('rating'))
        hostel.avg_rating = round(avg_rating['rating__avg'], 1) if avg_rating['rating__avg'] else 0

    return render(request, 'user/hostel_list.html', {'hostels': hostels})


def hostel_register(request):
    if request.method=='POST':
        name=request.POST.get('name')
        location=request.POST.get('location')
        room_types = request.POST.get('room_types')
        num_room= request.POST.get('num_rooms')
        facilities = request.POST.get('facilities')
        price_per_night = request.POST.get('price_per_night')
        owner_name = request.POST.get('owner_name')
        contact_number = request.POST.get('contact_number')
        email = request.POST.get('email')
        description = request.POST.get('description')
        image=request.FILES.get('image')
        password=request.POST.get('password')

        hostel=Hostel(
            name=name,
            location=location,
            room_types=room_types,
            num_rooms=num_room,
            facilities=facilities,
            price_per_night=price_per_night,
            owner_name=owner_name,
            contact_number=contact_number,
            email=email,
            description=description,
            image=image,
            password=password
        )
        hostel.save()
        return redirect('login')
    return render(request,'hostel/hostel_register.html')


def hostel_details(request):
    hid=request.GET.get('id')
    hostel= Hostel.objects.filter(id=hid).first()
    return render(request,'user/hostel_details.html',{'hostel':hostel})

def admin_hostel_details(request):
    hid = request.GET.get('id')
    hostel = Hostel.objects.filter(id=hid).first()

    if hostel:
        # average rating for this hostel
        avg = UserFeedback.objects.filter(hostel=hostel).aggregate(Avg('rating'))
        hostel.rating = round(avg['rating__avg'], 1) if avg['rating__avg'] is not None else 'N/A'

        # prepare feedback list with star strings and user names
        feedbacks = UserFeedback.objects.filter(hostel=hostel).order_by('-created_at')
        feedbacks_with_meta = []
        for f in feedbacks:
            stars = '⭐' * (f.rating if f.rating and f.rating > 0 else 0)
            user_name = f.user.name if getattr(f, 'user', None) else 'Anonymous'
            feedbacks_with_meta.append({'feedback': f, 'stars': stars, 'user_name': user_name})
    else:
        feedbacks_with_meta = []

    return render(request, 'admin/view_hostel_details.html', {
        'hostel': hostel,
        'feedbacks': feedbacks_with_meta,
        'num_reviews': len(feedbacks_with_meta),
    })


from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from .models import Hostel, HostelNotification
from django.db.models import Sum
from django.db.models import Sum
from .models import Room, RoomBooking, Payment

def hostelindex(request):
    hostel_id = request.session.get('id')

    if not hostel_id:
        return HttpResponse("Hostel ID not found in session.", status=400)

    hostel = get_object_or_404(Hostel, id=hostel_id)

    notifications = HostelNotification.objects.filter(
        hostel_id=hostel_id
    ).order_by('-created_at')

    # 🔹 Counts
    total_rooms = Room.objects.filter(hostel=hostel).count()

    total_beds = Room.objects.filter(hostel=hostel).aggregate(
        total=Sum('capacity')
    )['total'] or 0

    available_beds = Room.objects.filter(hostel=hostel).aggregate(
        total=Sum('available_beds')
    )['total'] or 0

    occupied_beds = total_beds - available_beds

    total_revenue = Payment.objects.filter(
        booking__hostel=hostel,
        payment_status="Success"
    ).aggregate(total=Sum('amount'))['total'] or 0

    

    context = {
        'hostel': hostel,
        'notifications': notifications,
        'total_rooms': total_rooms,
        'total_beds': total_beds,
        'available_beds': available_beds,
        'occupied_beds': occupied_beds,
        'total_revenue': total_revenue,
        
    }

    return render(request, 'hostelindex.html', context)



from hostelapp.models import Hostel, User_Register, RoomBooking, Complaint

def adminindex(request):
    total_hostels = Hostel.objects.count()
    total_users = User_Register.objects.count()
    total_bookings = RoomBooking.objects.count()
    total_complaints = Complaint.objects.count()

    context = {
        'total_hostels': total_hostels,
        'total_users': total_users,
        'total_bookings': total_bookings,
        'total_complaints': total_complaints,
    }

    return render(request, 'adminindex.html', context)


def admin_view_users(request):
    users = User_Register.objects.all()
    return render(request, 'admin/view_user.html', {'users': users})

def approve_user(request):
    user_id = request.GET.get('id')
    user = User_Register.objects.get(id=user_id)
    user.status = 'approved'
    user.save()
    messages.success(request, f'User {user.name} approved successfully.')
    return redirect('admin_view_users')

def activate_user(request):
    user_id = request.GET.get('id')
    user = User_Register.objects.get(id=user_id)
    user.is_active = True
    user.save()
    messages.success(request, f'User {user.name} activated successfully.')
    return redirect('admin_view_users')

def deactivate_user(request):
    user_id = request.GET.get('id')
    user = User_Register.objects.get(id=user_id)
    user.is_active = False
    user.save()
    messages.success(request, f'User {user.name} deactivated successfully.')
    return redirect('admin_view_users')

def admin_deactivate_user(request):
    user_id = request.GET.get('id')
    user  = User_Register.objects.get(id=user_id)
    user.status = 'deactivated'
    user.save()
    return redirect('admin_view_users')


def admin_view_hostels(request):
    hostels = Hostel.objects.all().annotate(rating=Avg('userfeedback__rating'))

    # Round rating for display or show 'N/A' when no ratings exist
    for h in hostels:
        h.rating = round(h.rating, 1) if h.rating is not None else 'N/A'

    return render(request, 'admin/view_hostel.html', {'hostel': hostels})

def admin_activate_hostel(request):
    hostel_id = request.GET.get('id')
    hostel = Hostel.objects.get(id=hostel_id)
    hostel.is_active = True
    hostel.save()
    messages.success(request, f'Hostel {hostel.name} activated successfully.')
    HostelNotification.objects.create(hostel_id=hostel_id,message='admin activated your account')
    return redirect('admin_view_hostel')

def amdin_deactivate_hostel(request):
    hostel_id = request.GET.get('id')
    hostel = Hostel.objects.get(id=hostel_id)
    hostel.is_active = False
    hostel.save()
    messages.success(request, f'Hostel {hostel.name} deactivated successfully.')
    HostelNotification.objects.create(hostel_id=hostel_id,message='admin deactivated your account')
    return redirect('admin_view_hostel')


def admin_approve_hostels(request):
    hostel_id = request.GET.get('id')
    hostel =  Hostel.objects.get(id=hostel_id)
    hostel.approved = 'approved'
    hostel.save()
    messages.success(request, f'Hostel {hostel.name} approved successfully.')
    HostelNotification.objects.create(hostel_id=hostel_id,message='admin approved your account')
    return redirect('admin_view_hostel')

def admin_update_hostel(request):
    hostel_id = request.GET.get('id')
    hostel = Hostel.objects.get(id=hostel_id)
    if request.method == 'POST':
        hostel.name = request.POST.get('name')
        hostel.name = request.POST.get('name')
        hostel.location = request.POST.get('location')
        hostel.room_types = request.POST.get('room_types')
        hostel.num_rooms = request.POST.get('num_rooms')
        hostel.facilities = request.POST.get('facilities')
        hostel.price_per_night = request.POST.get('price_per_night')
        hostel.owner_name = request.POST.get('owner_name')
        hostel.contact_number = request.POST.get('contact_number')
        hostel.email = request.POST.get('email')
        hostel.description = request.POST.get('description') # Checkbox input

        # Handle image upload if there’s a new image
        if 'image' in request.FILES:
            hostel.image = request.FILES['image']
        
        hostel.save()
        return redirect('view_hostel')
    return render(request, 'admin/update_hostel.html', {'hostel': hostel})


def admin_remove_hostel(request):
    hostel_id = request.GET.get('id')
    hostel = Hostel.objects.get(id=hostel_id)
    hostel.delete()
    return redirect('view_hostel')



def User_Hostel_Feedback(request):
    user_id = request.session.get('id')
    hostel_id = request.GET.get('id')
    print(user_id)
    print(hostel_id)

    if request.method == 'POST':
        rating = request.POST.get('rating')
        feedback = request.POST.get('feedback')

        UserFeedback(rating=rating,feedback=feedback,user_id=user_id,hostel_id=hostel_id).save()
        txt="""<script>alert("feedback uploaded...");window.location='/user_hostel_feedback/';</script>"""
        return HttpResponse(txt)
    return render(request,'user/user_hostel_feedback.html')

def hostel_view_user_feedback(request):
    hostel_id = request.session.get('id')
    feedback = UserFeedback.objects.filter(hostel_id=hostel_id)
    feedback_with_stars = []

    # Iterate through feedback and add a 'stars' list for each feedback
    for f in feedback:
        stars = ['⭐'] * f.rating  # Create a list of stars based on the rating
        feedback_with_stars.append({'feedback': f, 'stars': stars})

    return render(request, 'hostel/view_feedback.html', {'feedback_with_stars': feedback_with_stars})

def hostel_view_bookings(request):
    hostel_id = request.session.get('id')
    if not hostel_id:
        return redirect('login')

    bookings = RoomBooking.objects.filter(
        hostel_id=hostel_id,status='Confirmed'
    ).order_by('-booking_date')

    return render(request, 'hostel/view_room_bookings.html', {
        'bookings': bookings
    })

def vacate_booking(request, booking_id):
    try:
        booking = RoomBooking.objects.get(id=booking_id)

        # Prevent double vacate
        if booking.status == "Vacated":
            messages.warning(request, "Booking already vacated.")
            return redirect('hostel_view_bookings')

        room = booking.room

        # Increase available beds safely
        room.available_beds += booking.num_guests

        # Prevent exceeding capacity
        if room.available_beds > room.capacity:
            room.available_beds = room.capacity

        room.save()

        # Update booking status
        booking.status = "Vacated"
        booking.save()

        # Notify user
        UserNotification.objects.create(
            message=f"Your booking at {booking.hostel.name} has been vacated.",
            user=booking.user
        )

        messages.success(request, "Booking marked as vacated successfully.")

    except RoomBooking.DoesNotExist:
        messages.error(request, "Booking does not exist.")

    return redirect('hostel_view_bookings')


def hostel_view_hostelers(request):
    hostel_id = request.session.get('id')
    
    # Filter RoomBooking for the current hostel
    room_bookings = RoomBooking.objects.filter(hostel_id=hostel_id,status='accepted')
    
    # Get the users from these room bookings
    hostelers = User_Register.objects.filter(id__in=room_bookings.values('user_id'))

    # Prepare data for each user with total number of guests and booking ID
    hostelers_with_guests = []
    for user in hostelers:
        # Calculate total number of guests for each user
        total_guests = room_bookings.filter(user=user).aggregate(total_guests=models.Sum('num_guests'))['total_guests']
        
        # Get the booking ID for the user (assuming there's only one booking per user for the current hostel)
        booking_id = room_bookings.filter(user=user).first().id if room_bookings.filter(user=user).exists() else None
        
        hostelers_with_guests.append({
            'user': user,
            'total_guests': total_guests if total_guests else 0,
            'booking_id': booking_id
        })

    return render(request, 'hostel/view_hostelers.html', {'hostelers_with_guests': hostelers_with_guests})


def user_view_notifications(request):
    user_id = request.session.get('id')
    notifications = UserNotification.objects.filter(user_id=user_id).order_by('-created_at')
    unread_count = UserNotification.objects.filter(user_id=user_id, is_read=False).count()
    return render(request, 'user/user_view_notifications.html', {
        'notifications': notifications,
        'unread_count': unread_count
    })
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.timezone import now
from datetime import timedelta

def Hostel_view_notifications(request):
    hostel_id = request.session.get('id')

    if not hostel_id:
        return redirect('login')

    notifications = HostelNotification.objects.filter(
        hostel_id=hostel_id
    ).order_by('-created_at')

    return render(request, 'hostel/hostel_view_notifications.html', {
        'notifications': notifications
    })

def mark_as_read_by_hostel(request, notification_id):
    hostel_id = request.session.get('id')

    notification = get_object_or_404(
        HostelNotification,
        id=notification_id,
        hostel_id=hostel_id
    )

    notification.is_read = True
    notification.save()

    return redirect('Hostel_view_notifications')



from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.shortcuts import render, redirect



from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
def view_vacated_hostelers(request):
    hostel_id = request.session.get('id')

    if not hostel_id:
        return redirect('login')

    hostel = get_object_or_404(Hostel, id=hostel_id)

    vacated_bookings = RoomBooking.objects.filter(
        hostel=hostel,
        status="Vacated"
    ).select_related('user', 'room')

    return render(request, 'hostel/view_vacated_hostelers.html', {
        'hostel': hostel,
        'vacated_bookings': vacated_bookings,
    })




def search_hostels(request):
    query = request.GET.get("q", "")
    if query:
        hostels = Hostel.objects.filter(location__icontains=query)  # Adjust filter as needed
        data = [
            {
                "id": hostel.id,
                "name": hostel.name,
                "location": hostel.location,
                "price_per_night": hostel.price_per_night,
                "image_url": hostel.image.url,
                "owner_name": hostel.owner_name,
                "room_types": hostel.room_types,
            }
            for hostel in hostels
        ]
    else:
        data = []
    
    return JsonResponse(data, safe=False)




#manage room
def add_room(request):
    hostel_id = request.session.get('id')
    if not hostel_id:
        messages.error(request, "Hostel not logged in.")
        return redirect('login')

    hostel = Hostel.objects.get(id=hostel_id)
    room_type_list = [r.strip() for r in hostel.room_types.split(',')]

    if request.method == 'POST':
        room_number = request.POST.get('room_number')
        room_type = request.POST.get('room_type')
        capacity = int(request.POST.get('capacity'))

        Room.objects.create(
            hostel=hostel,
            room_number=room_number,
            room_type=room_type,
            capacity=capacity,
            available_beds=capacity  # Initially full availability
        )
        return redirect('view_rooms')

    return render(request, 'hostel/add_room.html', {
        'room_types': room_type_list
    })

def view_rooms(request):
    hostel_id = request.session.get('id')
    if not hostel_id:
        messages.error(request, "Hostel not logged in.")
        return redirect('login')
    rooms = Room.objects.filter(hostel_id=hostel_id)

    return render(request, 'hostel/view_rooms.html', {
        'rooms': rooms
    })

def edit_room(request, id):
    hostel_id = request.session.get('id')
    if not hostel_id:
        messages.error(request, "Hostel not logged in.")
        return redirect('login')

    hostel = Hostel.objects.get(id=hostel_id)
    room = Room.objects.get(id=id)

    room_type_list = [r.strip() for r in hostel.room_types.split(',')]

    if request.method == 'POST':
        room.room_number = request.POST.get('room_number')
        room.room_type = request.POST.get('room_type')
        room.capacity = int(request.POST.get('capacity'))

        # If capacity changed, adjust available beds safely
        if room.available_beds > room.capacity:
            room.available_beds = room.capacity

        room.save()
        return redirect('view_rooms')

    return render(request, 'hostel/edit_room.html', {
        'room': room,
        'room_types': room_type_list
    })

def delete_room(request, id):
    room = Room.objects.get(id=id)
    room.delete()
    return redirect('view_rooms')






#user view available rooms
def view_available_rooms(request, hostel_id):
    hostel = Hostel.objects.get(id=hostel_id)

    # Only show rooms that have available beds
    rooms = Room.objects.filter(
        hostel=hostel,
        available_beds__gt=0
    )

    return render(request, 'user/view_available_rooms.html', {
        'hostel': hostel,
        'rooms': rooms
    })


#book room
def book_room(request, hostel_id, room_id):

    user_id = request.session.get('id')
    if not user_id:
        return redirect('login')

    hostel = Hostel.objects.get(id=hostel_id)
    room = Room.objects.get(id=room_id)
    user = User_Register.objects.get(id=user_id)

    if request.method == 'POST':
        check_in = request.POST.get('check_in')
        check_out = request.POST.get('check_out')
        num_guests = int(request.POST.get('num_guests'))

        # 🔥 Capacity Check
        if num_guests > room.available_beds:
            messages.error(request, "Not enough beds available.")
            return redirect('book_room', hostel_id=hostel_id, room_id=room_id)

        booking = RoomBooking.objects.create(
            user=user,
            hostel=hostel,
            room=room,
            check_in=check_in,
            check_out=check_out,
            num_guests=num_guests,
            status="Pending Payment"
        )

        return redirect('payment_page', booking_id=booking.id)

    return render(request, 'user/book_room.html', {
        'hostel': hostel,
        'room': room
    })

#PAYMENT
from datetime import datetime

def payment_page(request, booking_id):
    booking = RoomBooking.objects.get(id=booking_id)
    room = booking.room
    hostel = booking.hostel

    # 🔥 Calculate total amount
    nights = (booking.check_out - booking.check_in).days
    amount = nights * hostel.price_per_night

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')

        # Basic Validation
        if payment_method == "Card":
            card_holder_name = request.POST.get('card_holder_name')
            card_number = request.POST.get('card_number')
            expiry_date = request.POST.get('expiry_date')
            cvv = request.POST.get('cvv')

            if len(card_number) != 16 or len(cvv) not in [3,4]:
                messages.error(request, "Invalid Card Details")
                return redirect(request.path)

            payment = Payment.objects.create(
                booking=booking,
                amount=amount,
                payment_method="Card",
                card_holder_name=card_holder_name,
                card_number=card_number,
                expiry_date=expiry_date,
                cvv=cvv,
                payment_status="Success"
            )

        elif payment_method == "UPI":
            upi_id = request.POST.get('upi_id')

            if "@" not in upi_id:
                messages.error(request, "Invalid UPI ID")
                return redirect(request.path)

            payment = Payment.objects.create(
                booking=booking,
                amount=amount,
                payment_method="UPI",
                upi_id=upi_id,
                payment_status="Success"
            )

        # 🔥 SUCCESS LOGIC
        booking.status = "Confirmed"
        booking.save()

        room.available_beds -= booking.num_guests
        room.save()

        HostelNotification.objects.create(
            hostel=hostel,
            message=f"New booking confirmed for Room {room.room_number}"
        )

        messages.success(request, "Payment Successful! Booking Confirmed.")
        return redirect('user_booking_history')

    return render(request, 'user/payment.html', {
        'booking': booking,
        'amount': amount
    })

def user_booking_history(request):
    user_id = request.session.get('id')
    if not user_id:
        return redirect('login')

    bookings = RoomBooking.objects.filter(
        user_id=user_id
    ).select_related('room', 'hostel').prefetch_related('payment_set')

    return render(request, 'user/room_booking_history.html', {
        'bookings': bookings
    })


def add_complaint(request):
    user_id = request.session.get('id')
    if not user_id:
        return redirect('login')

    booking_id = request.GET.get('booking_id')
    booking = RoomBooking.objects.get(id=booking_id)

    if request.method == 'POST':
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        Complaint.objects.create(
            user=booking.user,
            hostel=booking.hostel,
            subject=subject,
            message=message
        )

        messages.success(request, "Complaint submitted successfully.")
        return redirect('view_my_complaints')

    return render(request, 'user/add_complaint.html', {
        'booking': booking
    })


def view_my_complaints(request):
    user_id = request.session.get('id')
    complaints = Complaint.objects.filter(user_id=user_id).order_by('-created_at')

    return render(request, 'user/my_complaints.html', {
        'complaints': complaints
    })


def hostel_view_complaints(request):
    hostel_id = request.session.get('id')
    complaints = Complaint.objects.filter(hostel_id=hostel_id).order_by('-created_at')

    return render(request, 'hostel/view_complaints.html', {
        'complaints': complaints
    })


def resolve_complaint(request, complaint_id):
    complaint = Complaint.objects.get(id=complaint_id)

    if request.method == 'POST':
        response = request.POST.get('response')

        complaint.response = response
        complaint.status = "Resolved"
        complaint.save()

        messages.success(request, "Complaint marked as resolved.")
        return redirect('hostel_view_complaints')

    return render(request, 'hostel/resolve_complaint.html', {
        'complaint': complaint
    })


def add_visitor_record(request):
    hostel_id = request.session.get('id')
    if not hostel_id:
        return redirect('login')

    hostel = Hostel.objects.get(id=hostel_id)

    if request.method == "POST":
        month = request.POST.get('month')
        year = request.POST.get('year')
        total_visitors = request.POST.get('total_visitors')
        notes = request.POST.get('notes')

        VisitorRecord.objects.create(
            hostel=hostel,
            month=month,
            year=year,
            total_visitors=total_visitors,
            notes=notes
        )

        messages.success(request, "Visitor record added successfully.")
        return redirect('view_visitor_records')

    return render(request, 'hostel/add_visitor_record.html')

def view_visitor_records(request):
    hostel_id = request.session.get('id')
    records = VisitorRecord.objects.filter(hostel_id=hostel_id).order_by('-year', '-created_at')

    return render(request, 'hostel/view_visitor_records.html', {
        'records': records
    })

def edit_visitor_record(request, id):
    record = VisitorRecord.objects.get(id=id)

    if request.method == "POST":
        record.month = request.POST.get('month')
        record.year = request.POST.get('year')
        record.total_visitors = request.POST.get('total_visitors')
        record.notes = request.POST.get('notes')
        record.save()

        messages.success(request, "Visitor record updated successfully.")
        return redirect('view_visitor_records')

    return render(request, 'hostel/edit_visitor_record.html', {
        'record': record
    })

def delete_visitor_record(request, id):
    record = VisitorRecord.objects.get(id=id)
    record.delete()
    messages.success(request, "Visitor record deleted successfully.")
    return redirect('view_visitor_records')

def admin_view_visitor_records(request):

    admin_id = request.session.get('id')
    if not admin_id:
        return redirect('login')

    hostels = Hostel.objects.all()

    hostel_id = request.GET.get('hostel')

    if hostel_id:
        records = VisitorRecord.objects.filter(hostel_id=hostel_id)
    else:
        records = VisitorRecord.objects.all()

    records = records.select_related('hostel').order_by('-year', '-created_at')

    context = {
        'records': records,
        'hostels': hostels,
        'selected_hostel': hostel_id
    }

    return render(request, 'admin/view_visitor_records.html', context)
from django.db.models import Sum
from django.shortcuts import render
from .models import Hostel, RoomBooking, Complaint
from django.utils.timezone import now
from django.db.models import Sum
from django.shortcuts import render
from .models import Hostel, RoomBooking, Complaint
from django.utils.timezone import now

def admin_view_reports(request):

    hostels = Hostel.objects.all()
    selected_hostel_id = request.GET.get('hostel')

    bookings = RoomBooking.objects.all()
    complaints = Complaint.objects.all()

    if selected_hostel_id:
        bookings = bookings.filter(hostel_id=selected_hostel_id)
        complaints = complaints.filter(hostel_id=selected_hostel_id)

    # ✅ Filter using payment relation
    paid_bookings = bookings.filter(payment__payment_status="Success")

    total_revenue = paid_bookings.aggregate(
        total=Sum('payment__amount')
    )['total'] or 0

    monthly_revenue = paid_bookings.filter(
        payment__payment_date__month=now().month
    ).aggregate(
        total=Sum('payment__amount')
    )['total'] or 0

    context = {
        'hostels': hostels,
        'selected_hostel_id': selected_hostel_id,
        'total_revenue': total_revenue,
        'monthly_revenue': monthly_revenue,
        'total_bookings': bookings.count(),
        'total_complaints': complaints.count(),
    }

    return render(request, 'admin/admin_reports.html', context)


def hostel_profile(request):
    hostel_id = request.session.get('id')

    if not hostel_id:
        return redirect('login')

    hostel = get_object_or_404(Hostel, id=hostel_id)

    return render(request, 'hostel/hostel_profile.html', {
        'hostel': hostel
    })


def hostel_update_profile(request):
    hostel_id = request.session.get('id')

    if not hostel_id:
        return redirect('login')

    hostel = get_object_or_404(Hostel, id=hostel_id)

    if request.method == "POST":
        hostel.name = request.POST.get('name')
        hostel.location = request.POST.get('location')
        hostel.owner_name = request.POST.get('owner_name')
        hostel.contact_number = request.POST.get('contact_number')
        hostel.email = request.POST.get('email')
        hostel.description = request.POST.get('description')

        if request.FILES.get('image'):
            hostel.image = request.FILES.get('image')

        hostel.save()
        return redirect('hostel_profile')

    return render(request, 'hostel/hostel_update_profile.html', {
        'hostel': hostel
    })
