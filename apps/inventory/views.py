from django.shortcuts import render, get_object_or_404
from django.db.models import Sum, Value
from django.db.models.functions import Coalesce

from .models import (
    Item, Category, Supplier, Member,
    InventoryEntry, IssueTransaction, IssueItem,
    ReturnTransaction, ReturnItem
)


def dashboard(request):
    # total stock = sum of all InventoryEntry quantities
    stock_total = InventoryEntry.objects.aggregate(
        total=Sum('quantity')
    )['total'] or 0

    # low stock: items whose total InventoryEntry quantity <= 3
    from django.db.models import OuterRef, Subquery
    low_stock_items = Item.objects.annotate(
        stock_sum=Coalesce(Sum('stocks__quantity'), Value(0))
    ).filter(stock_sum__lte=3)
    
    context = {
        'total_items'    : Item.objects.count(),
        'total_members'  : Member.objects.count(),
        'total_issues'   : IssueTransaction.objects.count(),
        'total_returns'  : ReturnTransaction.objects.count(),
        'recent_issues'  : IssueTransaction.objects.select_related(
                               'member'
                           ).order_by('-issue_date')[:5],
        'low_stock_items': low_stock_items,
    }
    return render(request, 'inventory/dashboard.html', context)



def item_list(request):
    items = Item.objects.select_related('category').annotate(
        total_stock=Coalesce(Sum('stocks__quantity'), Value(0))
    )

    search = request.GET.get('q')
    if search:
        items = items.filter(item_name__icontains=search)

    cat_id = request.GET.get('category')
    if cat_id:
        items = items.filter(category__category_id=cat_id)

    context = {
        'items': items,
        'categories': Category.objects.all(),
        'search': search,
    }
    return render(request, 'inventory/item_list.html', context)


def item_detail(request, pk):
    item = get_object_or_404(Item, pk=pk)

    # total stock for this item across all InventoryEntry rows
    total_stock = InventoryEntry.objects.filter(item=item).aggregate(
        total=Sum('quantity')
    )['total'] or 0

    # all stock entries (who supplied, how many, when)
    stock_entries = InventoryEntry.objects.filter(
        item=item
    ).select_related('supplier').order_by('-purchase_date')

    # issue history for this item
    issue_history = IssueItem.objects.filter(item=item).select_related(
        'issue', 'issue__member'
    ).order_by('-issue__issue_date')[:10]

    context = {
        'item'         : item,
        'total_stock'  : total_stock,
        'stock_entries': stock_entries,
        'issue_history': issue_history,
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