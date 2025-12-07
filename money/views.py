from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta
from django.http import HttpResponse
import csv
from datetime import datetime
from .models import Asset, Liability, Transaction
from .forms import AssetForm, LiabilityForm, TransactionForm, ReportForm

@login_required
def dashboard(request):
    assets = Asset.objects.filter(user=request.user)
    liabilities = Liability.objects.filter(user=request.user)
    total_assets = assets.aggregate(total=Sum('value'))['total'] or 0
    total_liabilities = liabilities.aggregate(total=Sum('value'))['total'] or 0
    net_worth = total_assets - total_liabilities
    
    transactions = Transaction.objects.filter(user=request.user).order_by('-date')[:10]
    
    today = timezone.now().date()
    first_day = today.replace(day=1)
    credits = Transaction.objects.filter(user=request.user, type='credit', date__gte=first_day).aggregate(total=Sum('amount'))['total'] or 0
    expenses = Transaction.objects.filter(user=request.user, type='debit', category='expense', date__gte=first_day).aggregate(total=Sum('amount'))['total'] or 0
    assets_spent = Transaction.objects.filter(user=request.user, type='debit', category='asset', date__gte=first_day).aggregate(total=Sum('amount'))['total'] or 0
    liabilities_spent = Transaction.objects.filter(user=request.user, type='debit', category='liability', date__gte=first_day).aggregate(total=Sum('amount'))['total'] or 0
    total_debits = expenses + assets_spent + liabilities_spent
    net = credits - total_debits
    
    quotes = [
        "The rich acquire assets. The poor and middle class acquire liabilities that they think are assets. - Robert Kiyosaki",
        "The rich don't work for money; they make money work for them.",
        "Focus on building your asset column to achieve financial freedom."
    ]
    
    context = {
        'net_worth': net_worth,
        'assets': assets,
        'liabilities': liabilities,
        'transactions': transactions,
        'current_credits': credits,
        'current_expenses': expenses,
        'current_assets_spent': assets_spent,
        'current_liabilities_spent': liabilities_spent,
        'current_net': net,
        'quotes': quotes,
    }
    return render(request, 'money/dashboard.html', context)

@login_required
def asset_list(request):
    assets = Asset.objects.filter(user=request.user)
    return render(request, 'money/asset_list.html', {'assets': assets})

@login_required
def asset_create(request):
    if request.method == 'POST':
        form = AssetForm(request.POST)
        if form.is_valid():
            asset = form.save(commit=False)
            asset.user = request.user
            asset.save()
            messages.success(request, 'Asset added successfully.')
            return redirect('asset_list')
    else:
        form = AssetForm()
    return render(request, 'money/asset_form.html', {'form': form, 'title': 'Add Asset'})

@login_required
def asset_update(request, pk):
    asset = get_object_or_404(Asset, pk=pk, user=request.user)
    if request.method == 'POST':
        form = AssetForm(request.POST, instance=asset)
        if form.is_valid():
            form.save()
            messages.success(request, 'Asset updated successfully.')
            return redirect('asset_list')
    else:
        form = AssetForm(instance=asset)
    return render(request, 'money/asset_form.html', {'form': form, 'title': 'Update Asset'})

@login_required
def asset_delete(request, pk):
    asset = get_object_or_404(Asset, pk=pk, user=request.user)
    if request.method == 'POST':
        asset.delete()
        messages.success(request, 'Asset deleted successfully.')
        return redirect('asset_list')
    return render(request, 'money/confirm_delete.html', {'object': asset, 'type': 'Asset'})

@login_required
def liability_list(request):
    liabilities = Liability.objects.filter(user=request.user)
    return render(request, 'money/liability_list.html', {'liabilities': liabilities})

@login_required
def liability_create(request):
    if request.method == 'POST':
        form = LiabilityForm(request.POST)
        if form.is_valid():
            liability = form.save(commit=False)
            liability.user = request.user
            liability.save()
            messages.success(request, 'Liability added successfully.')
            return redirect('liability_list')
    else:
        form = LiabilityForm()
    return render(request, 'money/liability_form.html', {'form': form, 'title': 'Add Liability'})

@login_required
def liability_update(request, pk):
    liability = get_object_or_404(Liability, pk=pk, user=request.user)
    if request.method == 'POST':
        form = LiabilityForm(request.POST, instance=liability)
        if form.is_valid():
            form.save()
            messages.success(request, 'Liability updated successfully.')
            return redirect('liability_list')
    else:
        form = LiabilityForm(instance=liability)
    return render(request, 'money/liability_form.html', {'form': form, 'title': 'Update Liability'})

@login_required
def liability_delete(request, pk):
    liability = get_object_or_404(Liability, pk=pk, user=request.user)
    if request.method == 'POST':
        liability.delete()
        messages.success(request, 'Liability deleted successfully.')
        return redirect('liability_list')
    return render(request, 'money/confirm_delete.html', {'object': liability, 'type': 'Liability'})

@login_required
def transaction_list(request):
    transactions = Transaction.objects.filter(user=request.user).order_by('-date')
    return render(request, 'money/transaction_list.html', {'transactions': transactions})

@login_required
def transaction_create(request):
    if request.method == 'POST':
        form = TransactionForm(request.POST, user=request.user)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.user = request.user
            transaction.save()
            messages.success(request, 'Transaction added successfully.')
            return redirect('transaction_list')
    else:
        form = TransactionForm(user=request.user)
    return render(request, 'money/transaction_form.html', {'form': form, 'title': 'Add Transaction'})

@login_required
def transaction_update(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=transaction, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transaction updated successfully.')
            return redirect('transaction_list')
    else:
        form = TransactionForm(instance=transaction, user=request.user)
    return render(request, 'money/transaction_form.html', {'form': form, 'title': 'Update Transaction'})

@login_required
def transaction_delete(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        transaction.delete()
        messages.success(request, 'Transaction deleted successfully.')
        return redirect('transaction_list')
    return render(request, 'money/confirm_delete.html', {'object': transaction, 'type': 'Transaction'})

@login_required
def report(request):
    form = ReportForm(request.GET or None)
    start = None
    end = None
    credits = 0
    expenses = 0
    assets_spent = 0
    liabilities_spent = 0
    total_debits = 0
    net_income = 0
    
    if form.is_valid():
        start = form.cleaned_data['start_date']
        end = form.cleaned_data['end_date']
        credits = Transaction.objects.filter(user=request.user, type='credit', date__range=(start, end)).aggregate(total=Sum('amount'))['total'] or 0
        expenses = Transaction.objects.filter(user=request.user, type='debit', category='expense', date__range=(start, end)).aggregate(total=Sum('amount'))['total'] or 0
        assets_spent = Transaction.objects.filter(user=request.user, type='debit', category='asset', date__range=(start, end)).aggregate(total=Sum('amount'))['total'] or 0
        liabilities_spent = Transaction.objects.filter(user=request.user, type='debit', category='liability', date__range=(start, end)).aggregate(total=Sum('amount'))['total'] or 0
        total_debits = expenses + assets_spent + liabilities_spent
        net_income = credits - total_debits
    
    context = {
        'form': form,
        'start': start,
        'end': end,
        'credits': credits,
        'expenses': expenses,
        'assets_spent': assets_spent,
        'liabilities_spent': liabilities_spent,
        'total_debits': total_debits,
        'net_income': net_income,
    }
    return render(request, 'money/report.html', context)

@login_required
def report_csv(request, start, end):
    start_date = datetime.strptime(start, '%Y-%m-%d').date()
    end_date = datetime.strptime(end, '%Y-%m-%d').date()
    
    credits = Transaction.objects.filter(user=request.user, type='credit', date__range=(start_date, end_date)).aggregate(total=Sum('amount'))['total'] or 0
    expenses = Transaction.objects.filter(user=request.user, type='debit', category='expense', date__range=(start_date, end_date)).aggregate(total=Sum('amount'))['total'] or 0
    assets_spent = Transaction.objects.filter(user=request.user, type='debit', category='asset', date__range=(start_date, end_date)).aggregate(total=Sum('amount'))['total'] or 0
    liabilities_spent = Transaction.objects.filter(user=request.user, type='debit', category='liability', date__range=(start_date, end_date)).aggregate(total=Sum('amount'))['total'] or 0
    total_debits = expenses + assets_spent + liabilities_spent
    net_income = credits - total_debits
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="report_{start}_to_{end}.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Category', 'Amount'])
    writer.writerow(['Credits (Income)', credits])
    writer.writerow(['Expenses', expenses])
    writer.writerow(['Spent on Assets', assets_spent])
    writer.writerow(['Spent on Liabilities', liabilities_spent])
    writer.writerow(['Total Debits (Spending)', total_debits])
    writer.writerow(['Net Income', net_income])
    
    return response

@login_required
def monthly_reports(request):
    transactions = Transaction.objects.filter(user=request.user).order_by('date')
    if not transactions:
        return render(request, 'money/monthly_reports.html', {'reports': []})
    
    first_date = transactions.first().date
    last_date = transactions.last().date
    reports = []
    current_month = first_date.replace(day=1)
    
    while current_month <= last_date.replace(day=1):
        next_month = (current_month + timedelta(days=31)).replace(day=1)
        end_of_month = next_month - timedelta(days=1)
        
        credits = Transaction.objects.filter(user=request.user, type='credit', date__range=(current_month, end_of_month)).aggregate(total=Sum('amount'))['total'] or 0
        expenses = Transaction.objects.filter(user=request.user, type='debit', category='expense', date__range=(current_month, end_of_month)).aggregate(total=Sum('amount'))['total'] or 0
        assets_spent = Transaction.objects.filter(user=request.user, type='debit', category='asset', date__range=(current_month, end_of_month)).aggregate(total=Sum('amount'))['total'] or 0
        liabilities_spent = Transaction.objects.filter(user=request.user, type='debit', category='liability', date__range=(current_month, end_of_month)).aggregate(total=Sum('amount'))['total'] or 0
        total_debits = expenses + assets_spent + liabilities_spent
        net_income = credits - total_debits
        
        reports.append({
            'month': current_month.strftime('%B %Y'),
            'credits': credits,
            'expenses': expenses,
            'assets_spent': assets_spent,
            'liabilities_spent': liabilities_spent,
            'total_debits': total_debits,
            'net_income': net_income,
        })
        
        current_month = next_month
    
    return render(request, 'money/monthly_reports.html', {'reports': reports})