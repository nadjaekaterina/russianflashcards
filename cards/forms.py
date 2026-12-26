
# cards/forms.py

import re
import html
import unicodedata

from django import forms
from django.utils.html import strip_tags

from .models import Card


def normalize_answer(value):
    """Normalize an answer before comparing it with existing cards."""
    value = re.sub(
        r"</(p|div|li|h[1-6])\s*>",
        " ",
        value,
        flags=re.IGNORECASE
    )
    value = re.sub(
        r"<br\s*/?>",
        " ",
        value,
        flags=re.IGNORECASE
    )
    value = strip_tags(value)
    value = html.unescape(value)
    value = unicodedata.normalize("NFC", value)

    return " ".join(value.casefold().split())


class CardForm(forms.ModelForm):

    class Meta:
        model = Card
        fields = ["question", "answer", "box"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.duplicate_found = False

    def clean_answer(self):
        answer = self.cleaned_data["answer"]
        normalized = normalize_answer(answer)

        if not normalized:
            return answer

        existing_cards = Card.objects.all()

        # Exclude the current card when editing.
        if self.instance.pk:
            existing_cards = existing_cards.exclude(
                pk=self.instance.pk
            )

        for existing_card in existing_cards.only("answer"):

            if normalize_answer(existing_card.answer) == normalized:

                self.duplicate_found = True

                if self.data.get("confirm_duplicate") != "1":
                    raise forms.ValidationError(
                        "This answer already exists in another flashcard!"
                    )

                break

        return answer


class CardCheckForm(forms.Form):
    card_id = forms.IntegerField(required=True)
    solved = forms.BooleanField(required=False)
