from django import forms
from .models import WishlistItem

class WishlistItemForm(forms.ModelForm):
    """Форма для добавления заметок к товару в списке желаний"""
    class Meta:
        model = WishlistItem
        fields = ['notes']
        widgets = {
            'notes': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Добавьте заметки к этому товару...',
                'class': 'form-control'
            })
        }
        labels = {
            'notes': 'Заметки'
        }


class ShareWishlistForm(forms.Form):
    """Форма для отправки списка желаний по email"""
    email = forms.EmailField(
        label='Email получателя',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'example@email.com'
        })
    )
    message = forms.CharField(
        label='Сообщение',
        required=False,
        widget=forms.Textarea(attrs={
            'rows': 3,
            'class': 'form-control',
            'placeholder': 'Добавьте сообщение (необязательно)'
        })
    )