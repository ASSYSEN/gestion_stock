from django.urls import path
from .views import ProduitListView, ProduitDetailView, ConnexionView, MouvementCreateView, ProduitCreateView, FournisseurCreateView, FournisseurListView, InscriptionView, UtililsateurCreateView, DashboardView, UtilisateurListView, UtilisateurUpdateView, UtilisateurDeleteView, ProduitUpdateView, ProduitDeleteView, FournisseurUpdateView, FournisseurDeleteView
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Route pour la liste des produits skincare
    path('produits/', ProduitListView.as_view(), name='produit_list'),
    
    # Route pour le détail d'un produit spécifique
    path('produits/<int:pk>/', ProduitDetailView.as_view(), name='produit_detail'),

    path('accounts/login/', ConnexionView.as_view(), name='login'),
    path('mouvements/ajouter/', MouvementCreateView.as_view(), name='mouvement_create'),
    path('produits/ajouter/', ProduitCreateView.as_view(), name='produit_create'),
    path('produits/<int:pk>/', ProduitDetailView.as_view(), name='produit_detail'),
    path('utilisateurs/ajouter/', UtililsateurCreateView.as_view(), name='utilisateur_create'),
    path('fournisseurs/', FournisseurListView.as_view(), name='fournisseur_list'),
    path('accounts/register/', InscriptionView.as_view(), name='register'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html')),
    path('', DashboardView.as_view(), name='dashboard'),
    path('utilisateurs/', UtilisateurListView.as_view(), name='utilisateur_list'),
    path('utilisateurs/ajouter/', UtililsateurCreateView.as_view(), name='utilisateur_create'),
    path('utilisateurs/<int:pk>/modifier/', UtilisateurUpdateView.as_view(), name='utilisateur_update'),
    path('utilisateurs/<int:pk>/supprimer/', UtilisateurDeleteView.as_view(), name='utilisateur_delete'),
    path('produits/<int:pk>/modifier/', ProduitUpdateView.as_view(), name='produit_update'),
    path('produits/<int:pk>/supprimer/', ProduitDeleteView.as_view(), name='produit_delete'),
    path('fournisseurs/', FournisseurListView.as_view(), name='fournisseur_list'),
    path('fournisseurs/ajouter/', FournisseurCreateView.as_view(), name='fournisseur_create'), # 🌟 AJOUTÉ
    path('fournisseurs/<int:pk>/modifier/', FournisseurUpdateView.as_view(), name='fournisseur_update'), # 🌟 AJOUTÉ
    path('fournisseurs/<int:pk>/supprimer/', FournisseurDeleteView.as_view(), name='fournisseur_delete'), # 🌟 AJOUTÉ
]