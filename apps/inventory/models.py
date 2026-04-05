from django.db import models

# Create your models here.
''' Models List:
Category, Supplier, Member,  
Item, InventoryEntry,
IssueTransaction, IssueItem,
ReturnTransaction, ReturnItem
'''
class Category(models.Model):
    
    # custom primary key naming : category_id
    category_id = models.AutoField(primary_key=True)
    category_name = models.CharField(max_length=100)

    class Meta:
        verbose_name_plural = 'Categories'  # display categories instead of categorys
        ordering = ['category_name']        # default ordering

    def __str__(self):
        return self.category_name # shows name in admin panel
    
class Supplier(models.Model):
    
    SUPPLIER_TYPES = [ 
                      ('manufacturer', 'Manufacturer'), 
                      ('distributor', 'Distributor'), 
                      ('retailer', 'Retailer'), 
                      ('sponsor', 'Sponsor'),
                      ('campus', 'Campus'),
                      ]
    
    supplier_id = models.AutoField(primary_key=True) 
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=100, default='nepal')
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(unique=True, blank=True)
    type = models.CharField( max_length=20, choices=SUPPLIER_TYPES, default='distributor' )
    
    def __str__(self):
        return self.name
    

class Item(models.Model):
    item_id = models.AutoField(primary_key=True)
    item_name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT)

    # for system tracking/fraud detection
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.item_name    
    
class InventoryEntry(models.Model):
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='stocks')
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT)
    
    quantity = models.PositiveIntegerField()
    purchase_date = models.DateField()
    
    def __str__(self):
        return f'{self.item} - {self.supplier} (x{self.quantity})'
    
class Member(models.Model):
    
    ROLES = [
        ('admin', 'Admin'),
        ('student', 'Student'),
        ('member', 'Club Member'),
    ]
    
    member_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLES, default='student')
    
    def __str__(self):
        return f'{self.name} ({self.get_role_display()})'
    
                                    # ISSUE ACTION    
class IssueTransaction(models.Model):
    """Represents a transaction for issuing an item to a member.
    This model tracks which item was issued, to which member it was issued,
    who issued it, the quantity issued, the issue date, and the expected
    return date. The related_name values allow reverse access to a member's
    or item's associated issue transactions.
    """
    member = models.ForeignKey(Member, on_delete=models.PROTECT)
    issued_by = models.ForeignKey(
        Member,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='issued_by_transactions'
    )
    issue_date = models.DateField()
    expected_return_date = models.DateField()
    
    def __str__(self):
        return f'Issue #{self.id} - {self.member}'
    
class IssueItem(models.Model):
    issue = models.ForeignKey(
        IssueTransaction, on_delete=models.CASCADE, related_name='items'
        )
    
    item = models.ForeignKey(Item, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    
    def __str__(self):
        return f'{self.item} (x{self.quantity})'
    
                                    # RETURN ACTION
class ReturnTransaction(models.Model):
    issue_transaction = models.ForeignKey(
        IssueTransaction,
        on_delete=models.PROTECT,
        related_name='returns'
    )
    return_date = models.DateField()

    def __str__(self):
        return f'Return #{self.id} for Issue #{self.issue_transaction.id}'
    
class ReturnItem(models.Model):
    CONDITION_CHOICES = [
        ('good', 'Good'),
        ('damaged', 'Damaged'),
        ('lost', 'Lost'),
    ]

    return_transaction = models.ForeignKey(
        ReturnTransaction,
        on_delete=models.CASCADE,
        related_name='items'
    )

    issue_item = models.ForeignKey(
        IssueItem,
        on_delete=models.PROTECT
    )

    quantity_returned = models.PositiveIntegerField()

    condition = models.CharField(
        max_length=10,
        choices=CONDITION_CHOICES,
        default='good'
    )

    def __str__(self):
        return f'{self.issue_item.item} returned (x{self.quantity_returned})'