from django.contrib import admin

# Register your models here.
from .models import (
    Category, Supplier, 
    Item, InventoryEntry,
    Member,
    IssueTransaction, IssueItem,
    ReturnTransaction, ReturnItem
)

# ─── Category ───────────────────────────────────────
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['category_id', 'category_name']
    search_fields = ['category_name']


# ─── Supplier ───────────────────────────────────────
@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['supplier_id', 'name', 'email', 'phone', 'type']
    list_filter = ['type']
    search_fields = ['name', 'email']

# ─── InventoryEntry inline ───────────────────────────────
class InventoryEntryInline(admin.TabularInline):
    model = InventoryEntry
    extra = 1
    
# ─── Item ───────────────────────────────────────────
@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['item_id', 'item_name', 'category', 'get_total_quantity']
    list_filter = ['category']
    search_fields = ['item_name', 'description']
    readonly_fields = ['created_at', 'updated_at']

    inlines = [InventoryEntryInline]   # attach stock entries

    def get_total_quantity(self, obj):
        return sum(stock.quantity for stock in obj.stocks.all())

    get_total_quantity.short_description = 'Total Quantity'

# ─── InventoryEntry ─────────────────────────────────────────
@admin.register(InventoryEntry)
class InventoryEntryAdmin(admin.ModelAdmin):
    list_display = ['id', 'item', 'supplier', 'quantity', 'purchase_date']
    list_filter = ['supplier', 'purchase_date']
    search_fields = ['item__item_name', 'supplier__name']

    date_hierarchy = 'purchase_date'
    ordering = ['-purchase_date']
    autocomplete_fields = ['item', 'supplier']


# ─── Member ─────────────────────────────────────────
@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ['member_id', 'name', 'email', 'phone', 'role']
    list_filter = ['role']
    search_fields = ['name', 'email']


# ─── IssueItem inline ───────────────────────────────
class IssueItemInline(admin.TabularInline):
    model = IssueItem
    extra = 1
    min_num = 1


# ─── IssueTransaction ───────────────────────────────
@admin.register(IssueTransaction)
class IssueTransactionAdmin(admin.ModelAdmin):
    list_display = ['id', 'member', 'issued_by', 'issue_date', 'expected_return_date']
    list_filter = ['issue_date']
    search_fields = ['member__name']        
                        # Django lookup
    # Means: search the 'name' field on the related Member model 
    # So typing "Ramesh" in the search box finds all issues by Ramesh 
    # More examples: 
    # search_fields = ['item__item_name'] 
    # search by item name search_fields = ['member__email']
    # search by member email
    inlines = [IssueItemInline]
               
    date_hierarchy = 'issue_date'        
    autocomplete_fields = ['member']     
    ordering = ['-issue_date']           


# ─── ReturnItem inline ──────────────────────────────
class ReturnItemInline(admin.TabularInline):
    model = ReturnItem
    extra = 1
    min_num = 1


# ─── ReturnTransaction ──────────────────────────────
@admin.register(ReturnTransaction)
class ReturnTransactionAdmin(admin.ModelAdmin):
    list_display = ['id', 'issue_transaction', 'return_date']
    list_filter = ['return_date']
    inlines = [ReturnItemInline]


# ─── IssueItem standalone ───────────────────────────
@admin.register(IssueItem)
class IssueItemAdmin(admin.ModelAdmin):
    list_display = ['id', 'issue', 'item', 'quantity']
    list_filter = ['item']


# ─── ReturnItem standalone ──────────────────────────
@admin.register(ReturnItem)
class ReturnItemAdmin(admin.ModelAdmin):
    list_display = ['id', 'return_transaction', 'issue_item', 'quantity_returned', 'condition']
    list_filter = ['condition']