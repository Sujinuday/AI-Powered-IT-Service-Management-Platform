
from django.contrib import admin
from .models import Ticket, TicketComment, TicketHistory


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'category',
        'priority',
        'status',
        'created_by',
        'assigned_to',
        'created_at',
    )

    list_filter = ('category', 'priority', 'status')

    search_fields = ('title', 'description')


@admin.register(TicketComment)
class TicketCommentAdmin(admin.ModelAdmin):

    list_display = (
        'ticket',
        'author',
        'message',
        'created_at',
    )

    list_filter = ('created_at',)

    search_fields = (
        'message',
        'author__username',
        'ticket__title',
    )

@admin.register(TicketHistory)
class TicketHistoryAdmin(admin.ModelAdmin):

    list_display = (
        'ticket',
        'action',
        'performed_by',
        'description',
        'created_at',
    )

    list_filter = ('action', 'created_at')

    search_fields = (
        'ticket__title',
        'performed_by__username',
        'description',
    )

    readonly_fields = (
        'ticket',
        'performed_by',
        'action',
        'description',
        'old_value',
        'new_value',
        'created_at',
    )

