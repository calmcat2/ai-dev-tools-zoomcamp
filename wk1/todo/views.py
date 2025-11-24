from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Todo
from .forms import TodoForm
from .utils import TodoCalendar
from datetime import date, timedelta
import calendar

class TodoList(ListView):
    model = Todo
    ordering = ["resolved", "due_date"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        todos = self.get_queryset()
        
        context["unfinished_todos"] = todos.filter(resolved=False)
        context["finished_todos"] = todos.filter(resolved=True)
        context["today_todos"] = todos.filter(resolved=False, due_date=date.today())
        
        # Calendar logic
        try:
            year = int(self.request.GET.get('year', date.today().year))
            month = int(self.request.GET.get('month', date.today().month))
        except ValueError:
            year = date.today().year
            month = date.today().month

        cal = TodoCalendar(todos)
        context["calendar"] = cal.formatmonth(year, month, withyear=True)
        context["current_year"] = year
        context["current_month"] = month
        context["month_name"] = calendar.month_name[month]

        # Calculate previous and next month
        first_day = date(year, month, 1)
        prev_month_date = first_day - timedelta(days=1)
        context["prev_year"] = prev_month_date.year
        context["prev_month"] = prev_month_date.month

        # For next month, we can add 32 days to first day of current month to safely land in next month
        # then take the first day of that month
        days_in_month = calendar.monthrange(year, month)[1]
        next_month_date = first_day + timedelta(days=days_in_month + 1)
        context["next_year"] = next_month_date.year
        context["next_month"] = next_month_date.month
        
        return context

class TodoCreate(CreateView):
    model = Todo
    form_class = TodoForm
    success_url = reverse_lazy("todo_list")

class TodoUpdate(UpdateView):
    model = Todo
    form_class = TodoForm
    success_url = reverse_lazy("todo_list")

class TodoDelete(DeleteView):
    model = Todo
    success_url = reverse_lazy("todo_list")

def todo_resolve(request, pk):
    todo = get_object_or_404(Todo, pk=pk)
    todo.resolved = not todo.resolved
    todo.save()
    return redirect("todo_list")
