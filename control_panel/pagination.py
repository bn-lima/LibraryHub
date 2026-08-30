from rest_framework.pagination import PageNumberPagination

class AccountsListPagination(PageNumberPagination):
    page_size = 10
    max_page_size = 100
    page_size_query_param = "page_size"
    page_query_param = "page"

class PendingRegistrationPagination(PageNumberPagination):
    page_size  = 15
    max_page_size = 100
    page_size_query_param = "page_size"
    page_query_param = "page"

class BookListPagination(PageNumberPagination):
    page_size = 15
    page_query_param = "page"
    max_page_size = 100
    page_size_query_param = "page_size"

class LoanListPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
    page_query_param = "page"

class LoanReservationsListPagination(PageNumberPagination):
    page_query_param = "page"
    page_size = 15
    max_page_size = 150
    page_size_query_param = "page_size"