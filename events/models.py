from django.db import models


## event model
class Event(models.Model):

    STATUS_CHOICES = [

    ('upcoming', 'Upcoming'),

    ('ongoing', 'Ongoing'),

    ('completed', 'Completed'),

    ('cancelled', 'Cancelled'),

    ]

    title           = models.CharField(max_length=200)
    venue           = models.CharField(max_length=200)
    date            = models.DateField()
    total_seats     = models.PositiveIntegerField()
    available_seats = models.PositiveIntegerField()
    status          = models.CharField(max_length=20, choices=STATUS_CHOICES, default='upcoming')
    created_at      = models.DateTimeField(auto_now_add=True)


    def __str__(self):

        return f"{self.title} at {self.venue}"

    ## lets add custom table name, constraints as well (self learning purpose)
    class Meta:
        db_table = 'events'
        ordering = ['date']
        constraints = [
            models.CheckConstraint(
                condition=models.Q(available_seats__lte=models.F('total_seats')),
                name='available_lte_total_seats',
            ),
        ]



## Reservation model

class Reservation(models.Model):

    STATUS_CHOICES = [

    ('confirmed', 'Confirmed'),

    ('cancelled', 'Cancelled'),

    ]

    event          = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='reservations')
    attendee_name  = models.CharField(max_length=200)
    attendee_email = models.EmailField()
    seats_reserved = models.PositiveIntegerField()
    status         = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    created_at     = models.DateTimeField(auto_now_add=True)

    def __str__(self):

        return f"{self.attendee_name} - {self.event.title} ({self.seats_reserved} seats)"

    class Meta:
            db_table = 'reservations'
            ordering = ['-created_at']
            constraints = [
                models.CheckConstraint(
                    condition=models.Q(seats_reserved__gte=1),
                    name='seats_reserved_at_least_one',
                ),
            ]