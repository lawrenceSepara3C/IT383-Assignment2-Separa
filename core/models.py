import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.


class Department(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class TimeStampModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class User(AbstractUser):
    department_choices = [('IT', 'IT'), ('HR', 'HR'), ('SALES', 'Sales')]
    employee_id = models.CharField(
        max_length=20, unique=True, null=True, blank=True
    )
    department = models.ForeignKey(
        'Department', on_delete=models.SET_NULL, null=True, blank=True
    )

    def __str__(self):
        return f"{self.username} - {self.employee_id}"


class Asset(TimeStampModel):
    name = models.CharField(max_length=100)
    serial_number = models.CharField(max_length=50, unique=True)
    assigned_to = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='assets'
    )
    repair_cost = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )

    def __str__(self):
        return f"{self.name} ({self.serial_number})"


class Organization(TimeStampModel):
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Project(TimeStampModel):
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name='projects')
    name = models.CharField(max_length=100)
    budget = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return self.name


class LeaveRequest(TimeStampModel):
    requester = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='leave_requests')
    reason = models.TextField()
    approved_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approvals')
    is_approved = models.BooleanField(default=False)


class Product(TimeStampModel):
    name = models.CharField(max_length=100)
    stock_qty = models.IntegerField(default=0)


class Warehouse(TimeStampModel):
    location = models.CharField(max_length=100)
    products = models.ManyToManyField(Product, through='StockMovement')


class StockMovement(TimeStampModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE)
    quantity = models.IntegerField(
        help_text='Positive to add, negative to remove')
    notes = models.CharField(max_length=200, blank=True)

    def save(self, *args, **kwargs):
        # product.stock_qty = product.stock_qty + self.quantity
        self.product.stock_qty += self.quantity
        self.product.save()
        super().save(*args, **kwargs)


class MaintenanceLog(TimeStampModel):
    asset = models.ForeignKey(
        Asset, on_delete=models.CASCADE, related_name='maintenance_logs')
    description = models.TextField()
    cost = models.DecimalField(max_digits=10, decimal_places=2)
    date_repaired = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.asset.name} - ₱{self.cost}"
