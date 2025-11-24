from calendar import HTMLCalendar
from datetime import date
from django.urls import reverse

class TodoCalendar(HTMLCalendar):
    def __init__(self, todos=None):
        super().__init__()
        self.todos = todos or []

    def formatday(self, day, weekday):
        if day == 0:
            return '<td class="noday"></td>'
        
        todos_for_day = [
            t for t in self.todos 
            if t.due_date 
            and t.due_date.day == day 
            and t.due_date.month == self.month 
            and t.due_date.year == self.year
        ]
        d = ""
        for todo in todos_for_day:
            status_class = "resolved" if todo.resolved else "active"
            d += f'<a href="{reverse("todo_update", args=[todo.pk])}" class="calendar-todo {status_class}" title="{todo.title}">{todo.title}</a>'

        cssclass = "day"
        if date.today() == date(self.year, self.month, day):
            cssclass += " today"
        
        return f'<td class="{cssclass}"><div class="day-number">{day}</div><div class="day-events">{d}</div></td>'

    def formatweek(self, theweek):
        s = "".join(self.formatday(d, wd) for (d, wd) in theweek)
        return f"<tr>{s}</tr>"

    def formatmonth(self, year, month, withyear=True):
        self.year, self.month = year, month
        # Override to add class="calendar"
        s = super().formatmonth(self.year, self.month, withyear)
        return s.replace('<table border="0" cellpadding="0" cellspacing="0" class="month">', '<table class="calendar">')
