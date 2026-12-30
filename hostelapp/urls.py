from django.urls import path
from . import views
from .views import *


urlpatterns = [
    path('',views.index,name='index'),
    path('login/',views.login,name='login'),
    path('user_register/',views.user_register,name='user_register'),
    path('hostel_register/',views.hostel_register,name='hostel_register'),
    path('adminindex/',views.adminindex,name='adminindex'),
    path('userindex/',views.userindex,name='userindex'),
    path('hostelindex/',views.hostelindex,name='hostelindex'),
    path('admin_view_user/', views.admin_view_users, name='admin_view_users'),
    path('approve_user/', views.approve_user, name='approve_user'),
    path('deactivate_user/', views.deactivate_user, name='deactivate_user'),
    path('activate_user/', views.activate_user, name='activate_user'),
    path('admin_view_hostel/',views.admin_view_hostels,name='admin_view_hostel'),
    path('admin_approve_hostel/',views.admin_approve_hostels,name='admin_approve_hostel'),
    path('admin_activate_hostel/',views.admin_activate_hostel,name='admin_activate_hostel'),
    path('admin_deactivate_hostel/',views.amdin_deactivate_hostel,name='admin_deactivate_hostel'),
    path('user_profile_manage/',views. user_profile_manage, name='user_profile_manage'),
    path('user_view_hostel/',views.user_view_hostel,name='user_view_hostel'),
    path('hostel_details/',views.hostel_details,name='hostel_details'),
    # path('book_room/',views.book_room,name='book_room'),
    path('admin_view_hostel/',views.admin_view_hostels,name='admin_view_hostel'),
    path('admin_update_hostel/',views.admin_update_hostel,name='admin_update_hostel'),
    path('admin_remove_hostel/',views.admin_remove_hostel,name='admin_remove_hostel'),
    path('user_hostel_feedback/',views.User_Hostel_Feedback,name='user_hostel_feedback'),
    path('hostel_view_bookings/',views.hostel_view_bookings,name='hostel_view_bookings'),
    path('hostel_view_hostelers/',views.hostel_view_hostelers,name='hostel_view_hostelers'),
    path('user_view_notifications/',views.user_view_notifications,name='user_view_notifications'),
    # path('hostel_view_notifications/',views.Hostel_view_notifications,name='hostel_view_notifications'),
    path('hostel_view_feedback/',views.hostel_view_user_feedback,name='hostel_view_feedback'),
    path('admin_view_hostel_details/',views.admin_hostel_details,name='admin_view_hostel_details'),
    # path('room_booking_history/', views.room_booking_history, name='room_booking_history'),
    path('vacate_booking/<int:booking_id>/', views.vacate_booking, name='vacate_booking'),
    # path('accept_booking/', views.hostel_accept_booking, name='hostel_accept_booking'),
    path('hostel/vacated/', views.view_vacated_hostelers, name='view_vacated_hostelers'),
    path("search-hostels/", search_hostels, name="search_hostels"),


    #manage room
    path('hostel/add-room/', views.add_room, name='add_room'),
    path('hostel/view-rooms/', views.view_rooms, name='view_rooms'),
    path('hostel/edit-room/<int:id>/', views.edit_room, name='edit_room'),
    path('hostel/delete-room/<int:id>/', views.delete_room, name='delete_room'),
    #View rooms availble
    path('user/view-rooms/<int:hostel_id>/', views.view_available_rooms, name='view_available_rooms'),
    #book room
    path('user/book-room/<int:hostel_id>/<int:room_id>/', views.book_room, name='book_room'),
    #payment
    path('user/payment/<int:booking_id>/', views.payment_page, name='payment_page'),
    path('user/booking-history/', views.user_booking_history, name='user_booking_history'),

    path('user/add-complaint/', views.add_complaint, name='add_complaint'),
    path('user/my-complaints/', views.view_my_complaints, name='view_my_complaints'),
    path('hostel/resolve-complaint/<int:complaint_id>/', views.resolve_complaint, name='resolve_complaint'),
    path('hostel/complaints/', views.hostel_view_complaints, name='hostel_view_complaints'),

    path('hostel/add-visitor-record/', views.add_visitor_record, name='add_visitor_record'),
    path('hostel/view-visitor-records/', views.view_visitor_records, name='view_visitor_records'),
    path('hostel/edit-visitor-record/<int:id>/', views.edit_visitor_record, name='edit_visitor_record'),
    path('hostel/delete-visitor-record/<int:id>/', views.delete_visitor_record, name='delete_visitor_record'),
    path('mark-notification-read/<int:notification_id>/', views.mark_notification_as_read, name='mark_notification_as_read'),
    path('admin-view-visitor-records/', views.admin_view_visitor_records, name='admin_view_visitor_records'),
    path('hostel/notification/read/<int:notification_id>/', views.mark_as_read_by_hostel, name='mark_as_read_by_hostel'),
    path('hostel/notifications/', views.Hostel_view_notifications, name='Hostel_view_notifications'),
    path('hostel/notification/read/<int:notification_id>/', views.mark_as_read_by_hostel, name='mark_as_read_by_hostel'),
    path('hostel/profile/', views.hostel_profile, name='hostel_profile'),
    path('hostel/profile/update/', views.hostel_update_profile, name='hostel_update_profile'), 
    path('admin_reports/', views.admin_view_reports, name='admin_view_reports'),










]

