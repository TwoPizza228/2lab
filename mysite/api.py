from ninja import NinjaAPI, Schema
from ninja import FilterSchema, Field, Query
from django.db.models import Q
from books.models import Author, Book
from django.shortcuts import get_object_or_404
from datetime import date
from ninja import FilterSchema, FilterLookup
from ninja import File, UploadedFile
from typing import List
from typing import Annotated, Optional

api = NinjaAPI()

class UserSchema(Schema):
    username: str
    email: str
    first_name: str
    last_name: str

class Error(Schema):
    message: str
    
class AuthorIn(Schema):
    name: str
    surname: str
    patronymic: str
    birthdate: date
    
class AuthorOut(Schema):
    id: int
    name: str
    surname: str
    patronymic: str
    birthdate: date = None
    
class BookIn(Schema):
    title: str
    description: str = None
    author_id: int
    genre: str = None
    yearofcreate: int
    pages: int
    rating: int = 5 

class BookOut(Schema):
    id: int
    title: str
    description: str = None
    author: AuthorOut
    genre: str = None
    yearofcreate: int
    image: str = None
    pages: int
    rating: int
    
class BookFilterSchema(FilterSchema):
    title: Annotated[Optional[str], FilterLookup("title__icontains")] = None
    author: Annotated[Optional[str], FilterLookup([
        "author__name__icontains", 
        "author__surname__icontains", 
        "author__patronymic__icontains"])] = None
    author_id: Annotated[Optional[int], FilterLookup("author_id")] = None
    genre: Annotated[Optional[List[str]], FilterLookup("genre__in")] = None
    yearofcreatemin: Annotated[Optional[int], FilterLookup("yearofcreate__gte")] = None
    yearofcreatemax: Annotated[Optional[int], FilterLookup("yearofcreate__lte")] = None
    pagesmin: Annotated[Optional[int], FilterLookup("pages__gte")] = None
    pagesmax: Annotated[Optional[int], FilterLookup("pages__lte")] = None
    rating: Annotated[Optional[int], FilterLookup("rating")] = None 
    ratingmin: Annotated[Optional[int], FilterLookup("rating__gte")] = None  
    ratingmax: Annotated[Optional[int], FilterLookup("rating__lte")] = None 


@api.get("/me", response={200: UserSchema, 403: Error})
def me(request):
    if not request.user.is_authenticated:
        return 403, {"message": "Please sign in first"}
    return request.user

@api.post("/authors")
def create_author(request, payload: AuthorIn):
    author = Author.objects.create(**payload.dict())
    return {"id": author.id}

@api.get("/authors", response=List[AuthorOut])
def list_authors(request):
    qs = Author.objects.all()
    return qs


@api.put("/authors/{author_id}")
def update_author(request, author_id: int, payload: AuthorIn):
    author = get_object_or_404(Author, id=author_id)
    for attr, value in payload.dict().items():
        setattr(author, attr, value)
    author.save()
    return {"success": True}

@api.get("/authors/{author_id}", response=AuthorOut)
def get_author(request, author_id: int):
    author = get_object_or_404(Author, id=author_id)
    return author

@api.delete("/authors/{author_id}")
def delete_author(request, author_id: int):
    author = get_object_or_404(Author, id=author_id)
    author.delete()
    return {"success": True}

@api.post("/books")
def create_book(request, payload: BookIn, image: File[UploadedFile] = None):
    data = payload.dict()
    author_id = data.pop("author_id")
    book = Book.objects.create(author_id = author_id, **data)
    if image:
        book.image.save(image.name, image)
    return {"id": book.id}

@api.get("/books", response=List[BookOut])
def list_books(request, filters: Query[BookFilterSchema]):
    qs = Book.objects.all()
    qs = filters.filter(qs)
    return qs

@api.put("/books/{book_id}")
def update_books(request, book_id: int, payload: BookIn):
    book = get_object_or_404(Book, id=book_id)
    for attr, value in payload.dict().items():
        setattr(book, attr, value)
    book.save()
    return {"success": True}

@api.get("/books/{book_id}", response=BookOut)
def get_book(request, book_id: int):
    book = get_object_or_404(Book, id=book_id)
    return book

@api.delete("/books/{book_id}")
def delete_book(request, book_id: int):
    book = get_object_or_404(Book, id=book_id)
    book.delete()
    return {"success": True}