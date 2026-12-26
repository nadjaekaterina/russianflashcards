
# cards/views.py

import random

from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.db.models import Q
from django.views.generic import (
    ListView,
    CreateView,
    UpdateView,
    DeleteView,
)

from .models import Card
from .forms import CardCheckForm, CardForm


class CardListView(ListView):
    model = Card
    queryset = Card.objects.all().order_by("box", "-date_created")


class CardSearchView(ListView):
    model = Card
    template_name = "cards/search_results.html"
    context_object_name = "card_list"

    def get_queryset(self):
        query = self.request.GET.get("q", "").strip()

        if not query:
            return Card.objects.none()

        return Card.objects.filter(
            Q(question__icontains=query) |
            Q(answer__icontains=query)
        ).order_by("box", "-date_created")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["query"] = self.request.GET.get("q", "").strip()
        return context


class CardCreateView(CreateView):
    model = Card
    form_class = CardForm
    success_url = reverse_lazy("card-create")


class CardDeleteView(DeleteView):
    model = Card
    success_url = reverse_lazy("card-list")


class CardUpdateView(CardCreateView, UpdateView):
    success_url = reverse_lazy("card-list")


class BoxView(CardListView):
    template_name = "cards/box.html"
    form_class = CardCheckForm

    def get_queryset(self):
        return Card.objects.filter(box=self.kwargs["box_num"])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["box_number"] = self.kwargs["box_num"]

        if self.object_list:
            context["check_card"] = random.choice(self.object_list)

        return context

    def post(self, request, *args, **kwargs):
        form = self.form_class(request.POST)

        if form.is_valid():
            card = get_object_or_404(
                Card,
                id=form.cleaned_data["card_id"]
            )
            card.move(form.cleaned_data["solved"])

        return redirect(request.META.get("HTTP_REFERER"))
