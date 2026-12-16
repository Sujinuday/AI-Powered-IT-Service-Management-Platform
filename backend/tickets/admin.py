
from django.contrib import admin
from .models import Ticket, TicketComment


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
