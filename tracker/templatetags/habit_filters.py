from django import template
from datetime import date

register = template.Library()

@register.filter
def get_today_record(records):
    """Return today's record if it exists."""
    today = date.today()
    return records.filter(date=today).first()
