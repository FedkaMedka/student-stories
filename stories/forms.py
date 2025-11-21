from django import forms
from .models import Story, Tag


class StoryForm(forms.ModelForm):
    tags = forms.ModelMultipleChoiceField(
        queryset=Tag.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label='Теги'
    )

    class Meta:
        model = Story
        fields = ['title', 'text', 'university', 'study_form', 'admission_year', 'photo', 'document', 'tags']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Заголовок вашей истории'}),
            'text': forms.Textarea(attrs={'placeholder': 'Расскажите вашу историю поступления...', 'rows': 10}),
            'admission_year': forms.NumberInput(attrs={'min': 2000, 'max': 2030}),
        }
        labels = {
            'title': 'Заголовок',
            'text': 'Текст истории',
            'university': 'ВУЗ',
            'study_form': 'Форма обучения',
            'admission_year': 'Год поступления',
            'photo': 'Фото (необязательно)',
            'document': 'Документ (необязательно)',
        }