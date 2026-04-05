from django.shortcuts import render, get_object_or_404
from django.db.models import Sum, Value
from django.db.models.functions import Coalesce

from .models import (
    Item, Category, Supplier, Member,
    InventoryEntry, IssueTransaction, IssueItem,
    ReturnTransaction, ReturnItem
)


def dashboard(request):
    items = Item.objects.annotate(
        total_stock=Coalesce(Sum('stocks__quantity'), Value(0)),
        issued=Coalesce(Sum('issueitem__quantity'), Value(0)),
        returned=Coalesce(Sum('issueitem__returnitem__quantity_returned'), Value(0)),
    )

    # compute available
    for item in items:
        item.available_stock = item.total_stock - item.issued + item.returned

    low_stock_items = [item for item in items if item.available_stock <= 3]

    context = {
        'total_items': Item.objects.count(),
        'total_members': Member.objects.count(),
        'total_issues': IssueTransaction.objects.count(),
        'total_returns': ReturnTransaction.objects.count(),
        'recent_issues': IssueTransaction.objects.select_related('member').order_by('-issue_date')[:5],
        'low_stock_items': low_stock_items,
    }

    return render(request, 'inventory/dashboard.html', context)


def item_list(request):
    items = Item.objects.select_related('category').annotate(
        total_stock=Coalesce(Sum('stocks__quantity'), Value(0)),
        issued=Coalesce(Sum('issueitem__quantity'), Value(0)),
        returned=Coalesce(Sum('issueitem__returnitem__quantity_returned'), Value(0)),
    )

    # filters first — before the for loop
    search = request.GET.get('q')
    if search:
        items = items.filter(item_name__icontains=search)

    cat_id = request.GET.get('category')
    if cat_id:
        items = items.filter(category__category_id=cat_id)

    # loop runs last, after filtering is done
    for item in items:
        item.available_stock = item.total_stock - item.issued + item.returned

    context = {
        'items'     : items,
        'categories': Category.objects.all(),
        'search'    : search,
    }
    return render(request, 'inventory/item_list.html', context)

def item_detail(request, pk):
    item = get_object_or_404(Item, pk=pk)

    total_stock = item.stocks.aggregate(
        total=Sum('quantity')
    )['total'] or 0

    issued = IssueItem.objects.filter(item=item).aggregate(
        total=Sum('quantity')
    )['total'] or 0

    returned = ReturnItem.objects.filter(
        issue_item__item=item
    ).aggregate(
        total=Sum('quantity_returned')
    )['total'] or 0

    available_stock = total_stock - issued + returned

    stock_entries = item.stocks.select_related('supplier').order_by('-purchase_date')

    issue_items = IssueItem.objects.filter(item=item).select_related(
        'issue', 'issue__member'
    ).order_by('-issue__issue_date')[:10]

    context = {
        'item': item,
        'total_stock': total_stock,
        'available_stock': available_stock,
        'stock_entries': stock_entries,
        'issue_items': issue_items,
    }

    return render(request, 'inventory/item_detail.html', context)

def member_list(request):
    members = Member.objects.all()

    search = request.GET.get('q')
    if search:
        members = members.filter(name__icontains=search)

    role = request.GET.get('role')
    if role:
        members = members.filter(role=role)

    context = {
        'members': members,
        'roles'  : Member.ROLES,
        'search' : search,
    }
    return render(request, 'inventory/member_list.html', context)


def issue_list(request):
    issues = IssueTransaction.objects.select_related(
        'member', 'issued_by'
    ).prefetch_related('items__item').order_by('-issue_date')

    context = {'issues': issues}
    return render(request, 'inventory/issue_list.html', context)


def return_list(request):
    returns = ReturnTransaction.objects.select_related(
        'issue_transaction__member'
    ).prefetch_related('items__issue_item__item').order_by('-return_date')

    context = {'returns': returns}
    return render(request, 'inventory/return_list.html', context)