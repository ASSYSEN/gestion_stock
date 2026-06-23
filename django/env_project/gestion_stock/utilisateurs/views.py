from django.shortcuts import render
from django.contrib.auth.views import LoginView
from .forms import ConnexionForm
from django.views.generic.edit import CreateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from .models import MouvementStock
from .forms import MouvementStockForm, InscriptionForm
from django.views.generic import DetailView, ListView, CreateView, TemplateView, UpdateView, DeleteView
from .models import Produit, MouvementStock, Fournisseur
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Sum, F
from django.views.generic import ListView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Produit
from django.contrib.auth import get_user_model
Utilisateur = get_user_model()

class ProduitListView(LoginRequiredMixin, ListView):
    """Vue en liste pour afficher tous les produits skincare avec pagination."""
    model = Produit
    template_name = 'utilisateurs/produit_list.html'
    context_object_name = 'produits'
    paginate_by = 10  # Affiche 10 produits par page comme demandé par le PDF

    def get_queryset(self):
        """Optionnel : Permet de trier les produits par nom par défaut."""
        return Produit.objects.all().order_by('nom')


class ProduitDetailView(LoginRequiredMixin, DetailView):
    """Vue détaillée pour voir les infos complètes d'un produit spécifique."""
    model = Produit
    template_name = 'utilisateurs/produit_detail.html'
    context_object_name = 'produit'

class ConnexionView(LoginView):
    """Vue pour la connexion des utilisateurs de FaryCosmetics."""
    template_name = 'utilisateurs/connexion.html'
    authentication_form = ConnexionForm

class MouvementCreateView(LoginRequiredMixin, CreateView):
    """Vue pour créer un mouvement de stock avec restriction d'accès."""
    model = MouvementStock
    form_class = MouvementStockForm
    template_name = 'utilisateurs/mouvement_form.html'
    success_url = reverse_lazy('produit_list')  # Redirige vers le tableau de bord après validation

    def form_valid(self, form):
        # Sécurité : On attribue automatiquement l'utilisateur connecté à l'auteur du mouvement
        form.instance.auteur = self.request.user
        return super().form_valid(form)
    
class ProduitCreateView(LoginRequiredMixin, CreateView):
    model = Produit
    fields = ['nom', 'reference', 'prix', 'quantite_stock', 'seuil_alerte', 'fournisseur', 'categorie']
    template_name = 'utilisateurs/produit_form.html'
    success_url = reverse_lazy('produit_list')

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # Injection automatique des classes Bootstrap sur tous les champs
        for field in form.fields.values():
            field.widget.attrs.update({'class': 'form-control'})
        return form
    def test_func(self):
        """Seul le Responsable de Stock peut créer un produit."""
        return self.request.user.role == 'responsable' or self.request.user.is_superuser
    
class ProduitDetailView(LoginRequiredMixin, DetailView):
    model = Produit
    template_name = 'utilisateurs/produit_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Récupère tous les mouvements de ce produit, du plus récent au plus ancien
        context['mouvements'] = self.object.mouvements.all().order_by('-date_mouvement')
        return context
    
class FournisseurCreateView(LoginRequiredMixin, CreateView):
    model = Fournisseur
    fields = ['nom', 'telephone', 'email', 'adresse']
    template_name = 'utilisateurs/fournisseur_form.html'
    success_url = reverse_lazy('produit_create') # Redirige directement vers l'ajout de produit

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        for field in form.fields.values():
            field.widget.attrs.update({'class': 'form-control'})
        return form
    def test_func(self):
        """Seul le Responsable de Stock peut créer un fournisseur."""
        return self.request.user.role == 'responsable' or self.request.user.is_superuser
class FournisseurListView(LoginRequiredMixin, ListView):
    model = Fournisseur
    template_name = 'utilisateurs/fournisseur_list.html'
    context_object_name = 'fournisseurs'

class InscriptionView(CreateView):
    form_class = UserCreationForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('login')
class UtililsateurCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Utilisateur
    form_class = InscriptionForm
    template_name = 'utilisateurs/utilisateur_form.html'
    success_url = reverse_lazy('utilisateur_list')

    def test_func(self):
        return self.request.user.role == 'admin' or self.request.user.is_superuser

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'utilisateurs/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # 1. Données communes ou spécifiques au Responsable / Admin
        produits = Produit.objects.all()
        
        if user.role in ['admin', 'responsable'] or user.is_superuser:
            # Calcul de la valeur totale du stock (Masqué pour le magasinier)
            valeur = produits.aggregate(total=Sum(F('quantite_stock') * F('prix')))['total']
            context['valeur_totale'] = valeur if valeur else 0
            context['total_produits'] = produits.count()
            
            # Filtres pour les alertes critiques
            context['produits_critiques'] = produits.filter(quantite_stock__lte=F('seuil_alerte'))[:5]
            context['low_stock_count'] = produits.filter(quantite_stock__lte=F('seuil_alerte')).count()

        # 2. Données spécifiques au Magasinier (et visibles par tous pour le suivi)
        # On récupère les 10 derniers mouvements au lieu de 5 pour que son tableau soit bien fourni
        context['mouvements_recents'] = MouvementStock.objects.select_related('produit').order_by('-date_mouvement')[:10]
        
        return context


class UtilisateurListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    """Affiche la liste de tous les employés inscrits."""
    model = Utilisateur
    template_name = 'utilisateurs/utilisateur_list.html'
    context_object_name = 'employes'

    def test_func(self):
        return self.request.user.is_superuser or self.request.user.role == 'admin'

class UtilisateurUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Permet à l'admin de modifier les infos d'un employé (nom, email, rôle)."""
    model = Utilisateur
    form_class = InscriptionForm  # Réutilise ton formulaire existant
    template_name = 'utilisateurs/utilisateur_form.html'  # Réutilise le même design bordeaux
    success_url = reverse_lazy('utilisateur_list')

    def test_func(self):
        return self.request.user.is_superuser or self.request.user.role == 'admin'
    

class UtilisateurDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Permet à l'admin de supprimer définitivement un employé."""
    model = Utilisateur
    template_name = 'utilisateurs/utilisateur_confirm_delete.html'
    success_url = reverse_lazy('utilisateur_list')

    def test_func(self):
        return self.request.user.is_superuser or self.request.user.role == 'admin'
    
class ProduitUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Permet au responsable d'éditer les informations d'un produit cosmétique."""
    model = Produit
    fields = ['nom', 'reference', 'prix', 'seuil_alerte', 'fournisseur', 'categorie']
    template_name = 'utilisateurs/produit_form.html'
    success_url = reverse_lazy('dashboard')  # Ou la page de la liste des produits

    def test_func(self):
        # Uniquement pour le responsable ou l'admin
        return self.request.user.role in ['responsable', 'admin'] or self.request.user.is_superuser

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # On applique automatiquement le style Bootstrap aux champs du formulaire
        for field in form.fields.values():
            field.widget.attrs.update({'class': 'form-control'})
        return form

class ProduitDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Permet au responsable de supprimer définitivement un produit."""
    model = Produit
    template_name = 'utilisateurs/produit_confirm_delete.html'
    success_url = reverse_lazy('dashboard')

    def test_func(self):
        return self.request.user.role in ['responsable', 'admin'] or self.request.user.is_superuser
    
class FournisseurCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    """Permet d'ajouter un nouveau partenaire ou laboratoire."""
    model = Fournisseur
    fields = ['nom', 'contact_nom', 'email', 'telephone', 'adresse']
    template_name = 'utilisateurs/fournisseur_form.html'
    success_url = reverse_lazy('fournisseur_list')

    def test_func(self):
        # Uniquement pour le responsable ou l'admin
        return self.request.user.role in ['responsable', 'admin'] or self.request.user.is_superuser

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # On applique automatiquement le style Bootstrap propre aux champs du formulaire
        for field in form.fields.values():
            field.widget.attrs.update({'class': 'form-control', 'style': 'border-radius: 8px; padding: 10px;'})
        return form

class FournisseurUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Permet de modifier les coordonnées d'un fournisseur existant."""
    model = Fournisseur
    fields = ['nom', 'contact_nom', 'email', 'telephone', 'adresse']
    template_name = 'utilisateurs/fournisseur_form.html'
    success_url = reverse_lazy('fournisseur_list')

    def test_func(self):
        return self.request.user.role in ['responsable', 'admin'] or self.request.user.is_superuser

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        for field in form.fields.values():
            field.widget.attrs.update({'class': 'form-control', 'style': 'border-radius: 8px; padding: 10px;'})
        return form

class FournisseurDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Permet de retirer un fournisseur du système."""
    model = Fournisseur
    template_name = 'utilisateurs/fournisseur_confirm_delete.html'
    success_url = reverse_lazy('fournisseur_list')

    def test_func(self):
        return self.request.user.role in ['responsable', 'admin'] or self.request.user.is_superuser