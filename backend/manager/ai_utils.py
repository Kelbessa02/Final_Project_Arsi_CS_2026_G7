import openai
from django.conf import settings

openai.api_key = settings.OPENAI_API_KEY

def generate_summary_report(materials_data, assignments_data):
    prompt = f"""
    Generate a concise asset management report for a manager.
    Materials summary: {materials_data}
    Assignments summary: {assignments_data}
    Highlight any inactive items, anomalies, and recommendations.
    """
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500
    )
    return response.choices[0].message.content
