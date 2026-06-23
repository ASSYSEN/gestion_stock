from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group

class Command(BaseCommand):
    help = "Crée automatiquement les rôles Magasinier et Responsable Stock dans la base de données"

    def handle(self, *args, **options):
        # Liste des rôles spécifiques au Projet 1 (Gestion des stocks pour PME)
        roles = ['Magasinier', 'Responsable Stock']
        
        for role_name in roles:
            # get_or_create évite de recréer le groupe s'il existe déjà
            group, created = Group.objects.get_or_create(name=role_name)
            if created:
                self.stdout.write(self.style.SUCCESS(f"Rôle '{role_name}' créé avec succès."))
            else:
                self.stdout.write(self.style.WARNING(f"Rôle '{role_name}' existe déjà."))