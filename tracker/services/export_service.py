import csv
import io
from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def export_transactions_csv(transactions, filename='expense_report.csv'):
    """Generates a downloadable CSV file from a queryset of transactions."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    writer = csv.writer(response)
    writer.writerow(['Date', 'Type', 'Category', 'Amount', 'Description'])

    for tx in transactions:
        writer.writerow([
            tx.date.strftime('%Y-%m-%d'),
            tx.transaction_type.capitalize(),
            tx.category,
            f'{tx.amount:.2f}',
            tx.description,
        ])

    return response


def export_transactions_pdf(user, transactions, summary, period_label, filename='expense_report.pdf'):
    """Generates a clean PDF financial report using ReportLab."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph('Personal Expense Tracker - Financial Report', styles['Title']))
    elements.append(Spacer(1, 8))
    elements.append(Paragraph(f'<b>User:</b> {user.get_full_name() or user.username}', styles['Normal']))
    elements.append(Paragraph(f'<b>Period:</b> {period_label}', styles['Normal']))
    elements.append(Spacer(1, 12))

    summary_data = [
        ['Total Income', 'Total Expense', 'Remaining Balance'],
        [
            f"Rs. {summary['total_income']:.2f}",
            f"Rs. {summary['total_expense']:.2f}",
            f"Rs. {summary['remaining_balance']:.2f}",
        ],
    ]
    summary_table = Table(summary_data, colWidths=[160, 160, 160])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e293b')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 16))

    tx_data = [['Date', 'Type', 'Category', 'Amount (Rs.)', 'Description']]
    for tx in transactions:
        tx_data.append([
            tx.date.strftime('%Y-%m-%d'),
            tx.transaction_type.capitalize(),
            tx.category,
            f'{tx.amount:.2f}',
            (tx.description or '-')[:35],
        ])

    if len(tx_data) == 1:
        tx_data.append(['-', '-', 'No transactions found', '-', '-'])

    tx_table = Table(tx_data, colWidths=[75, 65, 95, 85, 160])
    tx_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0f766e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(tx_table)

    doc.build(elements)
    buffer.seek(0)

    response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response