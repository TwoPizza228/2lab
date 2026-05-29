from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class Author(models.Model):
    name = models.CharField(max_length=100) 
    surname = models.CharField(max_length=100) 
    patronymic = models.CharField(max_length=100) 
    birthdate =  models.DateField(null=True, blank=True)

class Book(models.Model):
    title = models.CharField(max_length=100)
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name="books")
    description = models.TextField(blank=True)
    genre = models.CharField(max_length=50)
    image = models.ImageField(upload_to="books/", null=True, blank=True)
    pages = models.IntegerField()
    yearofcreate = models.IntegerField()
    rating = models.IntegerField(
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    