from django.shortcuts import render, get_object_or_404 
from .models import ( Item, Category, Supplier, Member, IssueTransaction, IssueItem, ReturnTransaction )
''' Models List:
Category, Supplier, Member,  
Item, InventoryEntry,
IssueTransaction, IssueItem,
ReturnTransaction, ReturnItem
'''

# Create your views here.
def dashboard(request):
    context = {
        'total_items' : Item.objects.count(),
        'total_members' : Member.objects.count(),
        'total_issues' : IssueTransaction.objects.count(),
        'total_returns' : ReturnTransaction.objects.count(),
        'recent_issues' : IssueTransaction.objects.select_related('member').order_by('-issue_date')[:5],
        'low_stock_items': Item.objects.filter(total_quantity__lte=3),
    }
    return render(request, 'inventory/dashboard.html', context)


def item_detail(request, pk):
    item = get_object_or_404(Item, pk=pk)
    
    issue_history = IssueItem.objects.filter(item=item).select_related(
        'issue', 'issue__member'
    ).order_by('-issue__issue_date')[:10]

    context = {
        'item': item, 
        'issue_history': issue_history
    }
    return render(request, 'inventory/item_detail.html', context)

def item_list(request):
    items = Item.objects.select_related('category', 'supplier').all()
    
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
        'roles' : Member.ROLES,
        'search': search,
    }
    return render(request, 'inventory/member_list.html', context)


def issue_list(request):
    issues = IssueTransaction.objects.select_related('member', 'issued_by') \
        .prefetch_related('items__item') \
        .order_by('-issue_date')
    context = {'issues': issues}
    return render(request, 'inventory/issue_list.html', context)


def return_list(request):
    returns = ReturnTransaction.objects.select_related('issue_transaction__member') \
        .prefetch_related('items__issue_item__item') \
        .order_by('-return_date')
    context = {'returns': returns}
    return render(request, 'inventory/return_list.html', context)