from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.exceptions import ValidationError
from .models import CustomUser

class CustomUserCreationForm(UserCreationForm):
    phone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': '+7 (___) ___-__-__'
        }),
        label='Номер телефона'
    )
    full_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Смрнова Раиса Анатольевна'
        }),
        label='ФИО'
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-input',
            'placeholder': 'E-mail'
        }),
        required=True,
        label='Email'
    )
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Пароль'
        }),
        label='Пароль'
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Подтвердите пароль'
        }),
        label='Подтверждение пароля'
    )
    is_teacher = forms.BooleanField(
        required=False,
        label='Я преподаватель',
        help_text='После регистрации появится ЛК с расписанием и записями учеников. '
                  'Слоты вам назначит администратор.',
        widget=forms.CheckboxInput(attrs={'class': 'checkbox-input'}),
    )
    personal_consent = forms.BooleanField(
        required=False,
        label='Я даю согласие на обработку персональных данных',
        widget=forms.CheckboxInput(
            attrs={'class': 'checkbox-input'}
        ),
    )
    class Meta:
        model = CustomUser
        fields = ('phone', 'full_name', 'email', 'password1', 'password2')
        
    def clean_personal_consent(self):
        personal_consent = self.cleaned_data.get('personal_consent')
        if not personal_consent:
            raise ValidationError('Необходимо дать согласие на обработку персональных данных')
        return personal_consent
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not phone.replace('+', '').replace(' ', '').replace('-', '').replace('(', '').replace(')', '').isdigit():
            raise ValidationError('Введите корректный номер телефона')
        return phone
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
    
        if not phone:
            raise ValidationError('Номер телефона обязателен для заполнения')
        
        phone_cleaned = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        
        if not phone_cleaned.replace('+', '').isdigit():
            raise ValidationError('Номер может содержать только цифры, +, пробелы, дефисы и скобки')
        
        digits_only = phone_cleaned.replace('+', '')
        if len(digits_only) < 10:
            raise ValidationError('Номер телефона слишком короткий')
        
        if phone_cleaned.startswith('8'):
            phone_cleaned = '+7' + phone_cleaned[1:]
        elif phone_cleaned.startswith('7'):
            phone_cleaned = '+7' + phone_cleaned[1:]
        elif phone_cleaned.startswith('9'):
            phone_cleaned = '+7' + phone_cleaned
        elif not phone_cleaned.startswith('+7'):
            raise ValidationError('Номер должен начинаться с +7, 8, 7 или 9')
        
        digits_only = phone_cleaned.replace('+', '')
        if len(digits_only) != 11:
            raise ValidationError(f'Номер должен содержать 11 цифр. Сейчас: {len(digits_only)}')
        
        if digits_only == digits_only[0] * 11:
            raise ValidationError('Введите реальный номер телефона')
        
        if CustomUser.objects.filter(phone=phone_cleaned).exists():
            raise ValidationError('Этот номер телефона уже зарегистрирован')
        
        return phone_cleaned
    
    def clean_full_name(self):
        full_name = self.cleaned_data.get('full_name')
        
        if not full_name:
            raise ValidationError('ФИО обязательно для заполнения')
        
        name_parts = full_name.strip().split()
        if len(name_parts) < 2:
            raise ValidationError('Введите имя и фамилию')
        
        import re
        if not re.match(r'^[А-ЯЁа-яёA-Za-z\s\-]+$', full_name):
            raise ValidationError('ФИО может содержать только буквы, пробелы и дефисы')
        
        return full_name.strip()
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        
        if not email:
            raise ValidationError('Email обязателен для заполнения')
        
        if CustomUser.objects.filter(email=email).exists():
            raise ValidationError('Этот email уже зарегистрирован')
        
        return email
        
    def save(self, commit=True):
        user = super().save(commit=False)
        phone_clean = self.cleaned_data['phone'].replace('+', '').replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        user.username = f"user_{phone_clean[-10:]}"
        user.full_name = self.cleaned_data['full_name']

        if self.cleaned_data.get('is_teacher'):
            user.role = CustomUser.Role.TEACHER
        else:
            user.role = CustomUser.Role.CLIENT

        if commit:
            user.save()
        return user
    
class CustomAuthenticationForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Email или телефон'
        }),
        label='Email или телефон'
    )
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Пароль'
        }),
        label='Пароль'
    )
    
    def clean(self):
        username = self.cleaned_data.get('username')
        password = self.cleaned_data.get('password')
        
        if username and password:
            user = None
            
            try:
                user = CustomUser.objects.get(username=username)
            except CustomUser.DoesNotExist:
                pass
            
            if not user and '@' in username:
                try:
                    user = CustomUser.objects.get(email=username)
                except CustomUser.DoesNotExist:
                    pass
            
            if not user:
                try:
                    import re
                    phone_clean = re.sub(r'[^\d+]', '', username)
                    if phone_clean.startswith('8'):
                        phone_clean = '+7' + phone_clean[1:]
                    user = CustomUser.objects.get(phone=phone_clean)
                except CustomUser.DoesNotExist:
                    pass
            
            if user:
                if user.check_password(password):
                    self.cleaned_data['username'] = user.username
                else:
                    self.add_error('password', 'Неверный пароль')
                    return self.cleaned_data
            else:
                self.add_error('username', 'Пользователь с таким логином/email/телефоном не найден')
                return self.cleaned_data
        
        return super().clean()
    

class ProfileEditForm(forms.ModelForm):
    """Форма редактирования профиля"""
    
    class Meta:
        model = CustomUser
        fields = [
            'full_name', 
            'phone', 
            'email', 
            'bio', 
            'city', 
            'vk_url',
            'avatar'
        ]
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Иванов Иван Иванович'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': '+7 (999) 123-45-67'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-input',
                'placeholder': 'example@mail.ru'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-input',
                'rows': 4,
                'placeholder': 'Расскажите о себе...'
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Ваш город'
            }),
            'vk_url': forms.URLInput(attrs={         
                'class': 'form-input',
                'placeholder': 'https://vk.com/id12345'
            }),
            'avatar': forms.FileInput(attrs={
                'class': 'form-file-input',
                'accept': 'image/*'
            }),
        }
        labels = {
            'full_name': 'ФИО',
            'phone': 'Телефон',
            'email': 'Email',
            'bio': 'О себе',
            'city': 'Город',
            'vk_url': 'ВКонтакте',
            'avatar': 'Фото профиля',
        }