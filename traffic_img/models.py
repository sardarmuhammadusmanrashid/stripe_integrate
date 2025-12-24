from django.db import models
from django.contrib.auth.models import BaseUserManager,AbstractBaseUser
# Create your models here.
class UserManager(BaseUserManager):
    def create_user(self,email,password=None):
        if not email:
            raise ValueError('user must have an email address')
        user=self.model(
            email=self.normalize_email(email),
        )
        user.set_password(password)
        user.save(using=self._db)
        return user
    def create_superuser(self,email,password,**extra_fields):
        extra_fields.setdefault('is_staff',True)    
        extra_fields.setdefault('is_superuser',True)
        if extra_fields.get('is_staff') is not True:
            raise ValueError('superuser must have is_staff=True')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('superuser must have is_superuser=True')
       
        user=self.create_user(
            email=self.normalize_email(email),
            password=password,
        )
        user.is_superuser=True
        user.is_staff=True
        user.is_active=True
        user.save(using=self._db)
        return user
   


class Users(AbstractBaseUser):
    choices=(
        ('Admin','Admin'),
        ('User','User'),
    )
    email=models.EmailField(max_length=255,unique=True)
    city=models.CharField(max_length=20)
    name=models.CharField(max_length=20)
    # user_type=models.CharField(choices=choices,max_length=10,default='User')
    is_active=models.BooleanField(default=True)
    is_staff=models.BooleanField(default=False)
    is_superuser=models.BooleanField(default=False)
    USERNAME_FIELD='email'
    objects=UserManager()
    def __str__(self):
        return self.email
    def has_perm(self,perm,obj=None):
        return self.is_superuser
    def has_module_perms(self,app_label):
        return self.is_superuser
    


class Product(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name


class TrafficImage(models.Model):
    image_url = models.URLField()
    product_name = models.CharField(max_length=255)
    status = models.BooleanField(default=False)
    users = models.ForeignKey(
        Users,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    stripe_payment_id = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return str(self.product_name)