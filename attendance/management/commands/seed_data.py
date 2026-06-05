from django.core.management.base import BaseCommand
from attendance.models import Group, Student, Subject


class Command(BaseCommand):
    help = "Demo ma'lumotlarni bazaga yuklaydi"

    def handle(self, *args, **options):
        cs21, _ = Group.objects.get_or_create(name='CS-21')
        cs22, _ = Group.objects.get_or_create(name='CS-22')

        subjects_data = [
            ('Matematika', 'Nazarov A.', '9:00-10:30'),
            ('Fizika', 'Karimov B.', '10:45-12:15'),
            ('Dasturlash', 'Yusupov C.', '13:00-14:30'),
            ('Ingliz tili', 'Smirnova D.', '14:45-16:15'),
        ]
        for name, teacher, schedule in subjects_data:
            Subject.objects.get_or_create(name=name, defaults={'teacher': teacher, 'schedule': schedule})

        students = [
            ('ST001','Aliyev Jasur',cs21),('ST002','Karimova Malika',cs21),
            ('ST003','Toshmatov Bobur',cs21),('ST004','Yusupova Nilufar',cs21),
            ('ST005','Ergashev Akbar',cs21),('ST006','Holmatova Feruza',cs21),
            ('ST007','Boltayev Temur',cs21),('ST008','Usmonov Firdavs',cs21),
            ('ST009','Sobirov Nodir',cs21),('ST010','Jalolov Kamol',cs21),
            ('ST011','Raximova Barnogul',cs21),('ST012','Yunusov Lochinbek',cs21),
            ('ST013','Azimova Nasiba',cs21),('ST014','Nishonov Eldor',cs21),
            ('ST015','Nazarov Sardor',cs22),('ST016','Rashidova Lobar',cs22),
            ('ST017','Hamidov Ulugbek',cs22),('ST018','Mirzayeva Zulfiya',cs22),
            ('ST019','Qodirov Mansur',cs22),('ST020','Xasanova Maftuna',cs22),
            ('ST021','Normatova Dilorom',cs22),('ST022','Tursunova Gulnora',cs22),
            ('ST023','Haydarov Sherzod',cs22),('ST024','Mustafayev Sanjar',cs22),
            ('ST025','Ortiqova Mohira',cs22),('ST026','Ibragimov Diyorbek',cs22),
            ('ST027','Saidova Muslima',cs22),('ST028','Qosimova Shaxlo',cs22),
        ]
        count = sum(
            1 for sid, name, grp in students
            if Student.objects.get_or_create(student_id=sid, defaults={'full_name': name, 'group': grp})[1]
        )
        self.stdout.write(self.style.SUCCESS(f'✅ {count} yangi talaba yaratildi'))
