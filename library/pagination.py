from rest_framework.pagination import PageNumberPagination

class BookListPagination(PageNumberPagination): # Classe de paginação para BookListView
    page_query_param = "page"
    page_size_query_param = "page_size"
    page_size = 15
    max_page_size = 100