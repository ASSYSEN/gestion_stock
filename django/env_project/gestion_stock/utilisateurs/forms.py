from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import MouvementStock, Utilisateur

class ConnexionForm(AuthenticationForm):
    """Formulaire de connexion utilisant l'email à la place du username."""
    username = forms.EmailField(widget=forms.EmailInput(attrs={
        'class': 'form-control',
        'placeholder': 'Votre adresse email'
    }), label="Adresse email")
    
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Votre mot de passe'
    }), label="Mot de passe")

class InscriptionForm(forms.ModelForm):
    nom = forms.CharField(
        max_length=50, 
        required=True, 
        label="Nom",
        widget=forms.TextInput(attrs={'placeholder': 'Nom de l\'employé'})
    )
    prenom = forms.CharField(
        max_length=50, 
        required=True, 
        label="Prénom",
        widget=forms.TextInput(attrs={'placeholder': 'Prénom de l\'employé'})
    )
    email = forms.EmailField(
        required=True, 
        label="Adresse Email",
        widget=forms.EmailInput(attrs={'placeholder': 'exemple@mail.com'})
    )
    role = forms.ChoiceField(
        choices=[
            ('admin', 'Administrateur'),
            ('responsable', 'Responsable de Stock'),
            ('magasinier', 'Magasinier'),
        ],
        required=True,
        label="Rôle de l'employé"
    )
    adresse = forms.CharField(
        required=False, 
        label="Adresse", 
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Adresse physique'})
    )
    date_naissance = forms.DateField(
        required=False, 
        label="Date de naissance",
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    password = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={'placeholder': 'Définir un mot de passe'}),
        required=True
    )

    class Meta:
        model = Utilisateur
        fields = ('email', 'nom', 'prenom', 'role', 'adresse', 'date_naissance', 'photo_profil', 'password')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = self.cleaned_data["role"]
        user.set_password(self.cleaned_data["password"]) # Hachage sécurisé
        if commit:
            user.save()
        return user
    
class MouvementStockForm(forms.ModelForm):
    """Formulaire Bootstrap pour enregistrer un mouvement de stock."""
    class Meta:
        model = MouvementStock
        fields = ['produit', 'type_mouvement', 'quantite', 'motif']
        
        widgets = {
            'produit': forms.Select(attrs={'class': 'form-select'}),
            'type_mouvement': forms.Select(attrs={'class': 'form-select'}),
            'quantite': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'motif': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Vente boutique, Arrivage fournisseur, Perte...'}),
        }