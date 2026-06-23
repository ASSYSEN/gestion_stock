from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.conf import settings

class CustomUserManager(BaseUserManager):
    """Gestionnaire pour forcer l'utilisation de l'email comme identifiant unique."""
    
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("L'adresse email est obligatoire")
        email = self.normalize_email(email)
        
        # Sécurité pour nettoyer le dictionnaire d'arguments
        extra_fields.pop('username', None)
        
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """Version standard acceptée nativement par la commande Django."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        # On force le rôle technique de l'admin système
        extra_fields.setdefault('role', 'admin')

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        # On nettoie aussi ici au cas où
        extra_fields.pop('username', None)

        return self.create_user(email, password, **extra_fields)


class Utilisateur(AbstractUser):
    """Modèle utilisateur personnalisé conforme au PDF pour FaryCosmetics."""
    username = None 
    email = models.EmailField(unique=True, verbose_name="Adresse email")
    adresse = models.TextField(blank=True, null=True, verbose_name="Adresse")
    date_naissance = models.DateField(blank=True, null=True, verbose_name="Date de naissance")
    photo_profil = models.ImageField(upload_to='profils/', blank=True, null=True, verbose_name="Photo de profil")

    # 🌟 AJOUT DU SYSTÈME DE RÔLES DU CAHIER DES CHARGES
    ROLE_CHOICES = [
        ('admin', 'Administrateur'),
        ('responsable', 'Responsable de Stock'),
        ('magasinier', 'Magasinier'),
    ]
    role = models.CharField(
        max_length=20, 
        choices=ROLE_CHOICES, 
        default='magasinier', 
        verbose_name="Rôle de l'employé"
    )

    # C'est ces deux lignes qui guident la commande 'createsuperuser' :
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []  # Doit rester vide car l'email est déjà dans USERNAME_FIELD

    objects = CustomUserManager()  # <-- TRÈS IMPORTANT

    def __str__(self):
        return f"{self.email} ({self.get_role_display()})"


# ==========================================
# 2. GESTION DU STOCK DE FARYCOSMETICS
# ==========================================

class Fournisseur(models.Model):
    nom = models.CharField(max_length=100, verbose_name="Nom de l'entreprise")
    contact_nom = models.CharField(max_length=100, blank=True, verbose_name="Nom du contact")
    email = models.EmailField(blank=True, null=True, verbose_name="Adresse Email") # Sans unique=True pour l'instant
    telephone = models.CharField(max_length=20, verbose_name="Téléphone")
    adresse = models.TextField(blank=True, null=True, verbose_name="Adresse physique")

    def __str__(self):
        return self.nom


class Produit(models.Model):
    """Modèle pour les produits cosmétiques de FaryCosmetics."""
    nom = models.CharField(max_length=150, verbose_name="Nom du produit")
    reference = models.CharField(max_length=50, unique=True, verbose_name="Référence/Code Barre")
    prix = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Prix unitaire")
    quantite_stock = models.IntegerField(default=0, verbose_name="Quantité en stock")
    seuil_alerte = models.IntegerField(default=5, verbose_name="Seuil d'alerte stock bas")
    categorie = models.CharField(max_length=100, blank=True, null=True, verbose_name="Catégorie")
    fournisseur = models.ForeignKey(
        Fournisseur, 
        on_delete=models.SET_NULL, # 🌟 Plus sûr : évite de supprimer les produits en cascade
        null=True, 
        blank=True, 
        related_name="produits", 
        verbose_name="Fournisseur"
    )
    def __str__(self):
        return f"{self.nom} ({self.reference})"

    @property
    def est_en_alerte(self):
        """Retourne True si le stock est inférieur ou égal au seuil d'alerte."""
        return self.quantite_stock <= self.seuil_alerte


class MouvementStock(models.Model):
    CHOIX_TYPE = [
        ('ENTREE', 'Entrée de stock (Arrivage)'),
        ('SORTIE', 'Sortie de stock (Vente / Perte)'),
    ]
    
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE, related_name="mouvements", verbose_name="Produit")
    type_mouvement = models.CharField(max_length=10, choices=CHOIX_TYPE, verbose_name="Type de mouvement")
    quantite = models.PositiveIntegerField(verbose_name="Quantité")
    date_mouvement = models.DateTimeField(auto_now_add=True, verbose_name="Date du mouvement")
    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, verbose_name="Réalisé par")
    motif = models.CharField(max_length=255, blank=True, null=True, verbose_name="Motif / Commentaire")

    def __str__(self):
        return f"{self.type_mouvement} - {self.produit.nom} ({self.quantite})"

    def save(self, *args, **kwargs):
        """Met à jour automatiquement le stock du produit concerné."""
        if self.type_mouvement == 'ENTREE':
            self.produit.quantite_stock += self.quantite
        elif self.type_mouvement == 'SORTIE':
            self.produit.quantite_stock -= self.quantite
        
        # Sauvegarde la nouvelle quantité dans la table Produit
        self.produit.save()
        # Sauvegarde le mouvement normalement
        super().save(*args, **kwargs)