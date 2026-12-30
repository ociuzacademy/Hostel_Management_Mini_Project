from django.db import models
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from django.utils.timezone import now



class User_Register(models.Model):
    name=models.CharField(max_length=100)
    email=models.CharField(max_length=100)
    phone=models.CharField(max_length=100)
    password=models.CharField(max_length=100)
    place=models.CharField(max_length=100)
    status = models.CharField(max_length=20,default='approved')  # Indicates whether the user is approved by admin
    is_active = models.BooleanField(default=True)  # Indicates whether the account is active or deactivated
    utype = models.CharField(max_length=10,default='user')
    hostel_id = models.CharField(max_length=10,null=True,blank=True)
    proof = models.ImageField(upload_to='user_proof/')

  
class Hostel(models.Model):
    name = models.CharField(max_length=255)
    image = models.ImageField(upload_to='hostel_images/')  
    location = models.CharField(max_length=255)
    room_types = models.TextField()
    num_rooms = models.IntegerField(default=1)
    facilities = models.TextField()
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    owner_name = models.CharField(max_length=255)
    contact_number = models.CharField(max_length=15)
    email = models.EmailField()
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    password= models.CharField(max_length=100)
    utye = models.CharField(max_length=20,default='hostel')
    is_active = models.BooleanField(default=False)
    approved = models.CharField(max_length=100,default='pending')

class Room(models.Model):
    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE)
    room_number = models.CharField(max_length=20)
    room_type = models.CharField(max_length=100)
    capacity = models.IntegerField(default=1)
    available_beds = models.IntegerField(default=1)

    def __str__(self):
        return self.room_number

class RoomBooking(models.Model):
    user = models.ForeignKey(User_Register, on_delete=models.CASCADE)
    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE)

    check_in = models.DateField()
    check_out = models.DateField()
    num_guests = models.IntegerField()

    booking_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=50, default='Pending')

    def __str__(self):
        return f"{self.user} - {self.room.room_number}"


class Payment(models.Model):
    PAYMENT_METHODS = (
        ('Card', 'Card'),
        ('UPI', 'UPI'),
    )

    booking = models.ForeignKey(RoomBooking, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)

    card_holder_name = models.CharField(max_length=100, null=True, blank=True)
    card_number = models.CharField(max_length=16, null=True, blank=True)
    expiry_date = models.CharField(max_length=5, null=True, blank=True)
    cvv = models.CharField(max_length=4, null=True, blank=True)

    upi_id = models.CharField(max_length=100, null=True, blank=True)

    payment_status = models.CharField(max_length=20, default="Success")
    payment_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment for Booking {self.booking.id}"





class Complaint(models.Model):

    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Resolved', 'Resolved'),
    )

    user = models.ForeignKey(User_Register, on_delete=models.CASCADE)
    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE)

    subject = models.CharField(max_length=200)
    message = models.TextField()

    response = models.TextField(null=True, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.name} - {self.subject}"


class VisitorRecord(models.Model):

    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE)

    month = models.CharField(max_length=20)
    year = models.IntegerField()

    total_visitors = models.IntegerField()
    notes = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.hostel.name} - {self.month} {self.year}"



class UserFeedback(models.Model):
    user= models.ForeignKey(User_Register,on_delete=models.CASCADE,null=True,blank=True)
    hostel=models.ForeignKey(Hostel,on_delete=models.CASCADE,null=True,blank=True)
    rating=models.IntegerField()
    feedback=models.TextField()
    created_at=models.DateTimeField(auto_now_add=True)


class UserNotification(models.Model):
    user = models.ForeignKey(User_Register, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"Notification for {self.user.name}"
    

class HostelNotification(models.Model):
    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"Notification for {self.hostel.name}"
 