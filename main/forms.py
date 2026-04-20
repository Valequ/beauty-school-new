"""Формы приложения main."""

import re

from django import forms

from .models import CallbackRequest

PHONE_RE = re.compile(r'^\+?[\d\s\-\(\)]{7,20}$')


class CallbackRequestForm(forms.ModelForm):
    """
    Форма «перезвоните мне» в личном кабинете.

    Минимально необходимый набор: телефон обязателен, комментарий — нет.
    Привязка к пользователю происходит во view, поэтому в полях формы её нет.
    """

    class Meta:
        model = CallbackRequest
        fields = ('phone', 'comment')
        widgets = {
            'phone': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': '+7 (___) ___-__-__',
                'autocomplete': 'tel',
            }),
            'comment': forms.Textarea(attrs={
                'class': 'form-input',
                'rows': 3,
                'placeholder': 'Удобное время, тема разговора и т.д. (необязательно)',
                'maxlength': 1000,
            }),
        }
        labels = {
            'phone': 'Телефон',
            'comment': 'Комментарий',
        }

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()
        if not PHONE_RE.match(phone):
            raise forms.ValidationError(
                'Введите телефон в формате +7 (XXX) XXX-XX-XX',
            )
        return phone
