from .models import UserNotification, Complaint, User_Register

def notification_data(request):
    unread_count = 0
    complaint_count = 0

    user_id = request.session.get('id')

    if user_id:
        try:
            user = User_Register.objects.get(id=user_id)

            unread_count = UserNotification.objects.filter(
                user=user,
                is_read=False
            ).count()

            complaint_count = Complaint.objects.filter(
                user=user,
                status='pending'
            ).count()

        except User_Register.DoesNotExist:
            pass

    return {
        'unread_count': unread_count,
        'complaint_count': complaint_count,
    }

from .models import HostelNotification, Hostel

def hostel_notification_data(request):
    unread_count = 0

    hostel_id = request.session.get('id')

    if hostel_id:
        try:
            hostel = Hostel.objects.get(id=hostel_id)

            unread_count = HostelNotification.objects.filter(
                hostel=hostel,
                is_read=False
            ).count()

        except Hostel.DoesNotExist:
            pass

    return {
        'unread_count': unread_count,
    }