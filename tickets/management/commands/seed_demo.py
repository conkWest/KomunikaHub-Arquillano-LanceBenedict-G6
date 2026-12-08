"""Seed reference data, demo accounts, and sample incident tickets.

    python manage.py seed_demo
Safe to run more than once (uses get_or_create and only seeds sample tickets when none exist).
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from tickets.models import (
    FieldTeam,
    IncidentCategory,
    IncidentTicket,
    TicketAssignment,
    TicketRemark,
    TicketStatusLog,
    Zone,
)

ZONES = [
    ('Z-01', 'Purok 1 - Riverside'),
    ('Z-02', 'Purok 2 - Market Area'),
    ('Z-03', 'Purok 3 - Hillside'),
    ('Z-04', 'Purok 4 - Poblacion'),
]
CATEGORIES = [
    ('Road and Drainage Damage', 'Potholes, broken roads, clogged canals'),
    ('Streetlight or Electrical', 'Broken streetlights, exposed wires'),
    ('Garbage and Sanitation', 'Uncollected garbage, illegal dumping'),
    ('Water Supply', 'No water, leaks, low pressure'),
    ('Public Safety Hazard', 'Fallen poles, unsafe structures'),
    ('Noise Disturbance', 'Loud music, construction noise'),
    ('Flooding or Fallen Tree', 'Flood water, obstructing trees'),
]
TEAMS = [
    ('Maintenance Crew A', 'Roads and drainage', '0917-000-0001'),
    ('Sanitation Team', 'Garbage and sanitation', '0917-000-0002'),
    ('Peacekeeping (Tanod) Unit', 'Safety and noise', '0917-000-0003'),
    ('Electrical Response Team', 'Streetlights and wiring', '0917-000-0004'),
]
PASSWORD = 'Komunika#2026'
USERS = [
    ('staff_demo', 'staff', 'Maria', 'Santos', 'staff_demo@komunikahub.test'),
    ('resident_demo', 'resident', 'Juan', 'Dela Cruz', 'resident_demo@komunikahub.test'),
    ('resident_demo2', 'resident', 'Ana', 'Reyes', 'resident_demo2@komunikahub.test'),
]


class Command(BaseCommand):
    help = 'Seed zones, incident categories, field teams, demo accounts, and sample tickets.'

    def handle(self, *args, **options):
        zones = {}
        for code, name in ZONES:
            zones[code], _ = Zone.objects.get_or_create(code=code, defaults={'name': name})

        categories = {}
        for name, desc in CATEGORIES:
            categories[name], _ = IncidentCategory.objects.get_or_create(
                name=name, defaults={'description': desc}
            )

        teams = {}
        for name, spec, phone in TEAMS:
            teams[name], _ = FieldTeam.objects.get_or_create(
                name=name, defaults={'specialization': spec, 'contact_number': phone}
            )

        User = get_user_model()
        users = {}
        for username, role, first, last, email in USERS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'role': role,
                    'first_name': first,
                    'last_name': last,
                    'email': email,
                    'is_staff': role == 'staff',
                },
            )
            if created:
                user.set_password(PASSWORD)
                user.save()
            users[username] = user

        if IncidentTicket.objects.count() == 0:
            self._seed_sample_tickets(users, zones, categories, teams)

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded. Demo accounts (password: {PASSWORD}): ' + ', '.join(u[0] for u in USERS)
            )
        )

    def _seed_sample_tickets(self, users, zones, categories, teams):
        year = timezone.now().year
        staff = users['staff_demo']
        res1 = users['resident_demo']
        res2 = users['resident_demo2']

        # 1. Pending (unassigned) ticket for resident_demo
        t1 = IncidentTicket.objects.create(
            ticket_no=f'KH-{year}-00001',
            reporter=res1,
            category=categories['Streetlight or Electrical'],
            zone=zones['Z-01'],
            title='Streetlight out near Riverside Chapel',
            location_details='Corner of Riverside Road and Chapel Alley',
            description='The street lamp near the chapel has been completely dark for three nights, making the walkway unsafe after 7 PM.',
            urgency=IncidentTicket.HIGH,
            status=IncidentTicket.PENDING,
        )
        TicketStatusLog.objects.create(
            ticket=t1, changed_by=res1, old_status=None, new_status=IncidentTicket.PENDING,
            remarks='Ticket submitted',
        )

        # 2. In Progress (assigned) ticket for resident_demo
        t2 = IncidentTicket.objects.create(
            ticket_no=f'KH-{year}-00002',
            reporter=res1,
            category=categories['Road and Drainage Damage'],
            zone=zones['Z-02'],
            title='Clogged storm drain outside public market',
            location_details='North entrance of Purok 2 Market Area',
            description='Heavy rain pools near the market entrance because the main storm drain grate is blocked with silt and plastic debris.',
            urgency=IncidentTicket.CRITICAL,
            status=IncidentTicket.IN_PROGRESS,
        )
        TicketStatusLog.objects.create(
            ticket=t2, changed_by=res1, old_status=None, new_status=IncidentTicket.PENDING,
            remarks='Ticket submitted',
        )
        TicketAssignment.objects.create(
            ticket=t2, team=teams['Maintenance Crew A'], assigned_by=staff,
        )
        TicketStatusLog.objects.create(
            ticket=t2, changed_by=staff, old_status=IncidentTicket.PENDING,
            new_status=IncidentTicket.IN_PROGRESS,
            remarks='Dispatched Maintenance Crew A for drain clearing.',
        )
        TicketRemark.objects.create(
            ticket=t2, author=staff, visibility=TicketRemark.PUBLIC,
            remark_text='Maintenance Crew A is on site clearing the storm drain grate.',
        )

        # 3. Resolved ticket for resident_demo
        t3 = IncidentTicket.objects.create(
            ticket_no=f'KH-{year}-00003',
            reporter=res1,
            category=categories['Garbage and Sanitation'],
            zone=zones['Z-04'],
            title='Missed waste collection along Poblacion Lane',
            location_details='Block 4 Poblacion Lane near barangay hall',
            description='Household garbage sacks from Tuesday morning were left uncollected along the curb and are attracting stray dogs.',
            urgency=IncidentTicket.MEDIUM,
            status=IncidentTicket.RESOLVED,
            resolution_summary='Sanitation Team completed pickup and disinfected the curb area.',
            resolved_at=timezone.now(),
        )
        TicketStatusLog.objects.create(
            ticket=t3, changed_by=res1, old_status=None, new_status=IncidentTicket.PENDING,
            remarks='Ticket submitted',
        )
        TicketAssignment.objects.create(
            ticket=t3, team=teams['Sanitation Team'], assigned_by=staff,
        )
        TicketStatusLog.objects.create(
            ticket=t3, changed_by=staff, old_status=IncidentTicket.PENDING,
            new_status=IncidentTicket.IN_PROGRESS, remarks='Assigned to Sanitation Team.',
        )
        TicketStatusLog.objects.create(
            ticket=t3, changed_by=staff, old_status=IncidentTicket.IN_PROGRESS,
            new_status=IncidentTicket.RESOLVED, remarks='Collection completed and verified.',
        )

        # 4. Pending ticket for resident_demo2
        t4 = IncidentTicket.objects.create(
            ticket_no=f'KH-{year}-00004',
            reporter=res2,
            category=categories['Noise Disturbance'],
            zone=zones['Z-03'],
            title='Late-night karaoke past curfew hours',
            location_details='Upper Hillside Street near basketball court',
            description='Loud amplified music has been playing past 11 PM for two consecutive evenings near the hillside court.',
            urgency=IncidentTicket.LOW,
            status=IncidentTicket.PENDING,
        )
        TicketStatusLog.objects.create(
            ticket=t4, changed_by=res2, old_status=None, new_status=IncidentTicket.PENDING,
            remarks='Ticket submitted',
        )
