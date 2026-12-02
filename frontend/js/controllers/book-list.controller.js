(function () {
  "use strict";

  angular
    .module("libraryApp")
    .controller("BookListController", [
      "APP_CONFIG",
      "BookService",
      BookListController,
    ]);

  function BookListController(APP_CONFIG, BookService) {
    var vm = this;

    vm.books = [];
    vm.categories = APP_CONFIG.categories;
    vm.filters = { search: "", category: "", sort: "", order: "asc" };
    vm.loading = false;
    vm.busyBookId = null;
    vm.errorMessage = "";
    vm.deleteTarget = null;
    vm.loadBooks = loadBooks;
    vm.applyFilters = loadBooks;
    vm.sortBy = sortBy;
    vm.getSortIndicator = getSortIndicator;
    vm.resetFilters = resetFilters;
    vm.clearError = clearError;
    vm.openBorrowModal = openBorrowModal;
    vm.closeBorrowModal = closeBorrowModal;
    vm.handleBorrowed = handleBorrowed;
    vm.returnBook = returnBook;
    vm.openDeleteModal = openDeleteModal;
    vm.closeDeleteModal = closeDeleteModal;
    vm.handleDeleted = handleDeleted;

    loadBooks();

    function loadBooks() {
      vm.loading = true;
      vm.errorMessage = "";

      BookService.list(vm.filters)
        .then(function (books) {
          vm.books = books;
        })
        .catch(function (error) {
          vm.errorMessage = BookService.getErrorMessage(
            error,
            "Failed to load books.",
          );
        })
        .finally(function () {
          vm.loading = false;
        });
    }

    function resetFilters() {
      vm.filters.search = "";
      vm.filters.category = "";
      vm.filters.sort = "";
      vm.filters.order = "asc";
      loadBooks();
    }

    function sortBy(field) {
      if (vm.filters.sort === field) {
        vm.filters.order = vm.filters.order === "asc" ? "desc" : "asc";
      } else {
        vm.filters.sort = field;
        vm.filters.order = "asc";
      }
      loadBooks();
    }

    function getSortIndicator(field) {
      if (vm.filters.sort !== field) {
        return "";
      }
      return vm.filters.order === "asc" ? "▲" : "▼";
    }

    function clearError() {
      vm.errorMessage = "";
    }
    function replaceBookInList(updatedBook) {
      for (var i = 0; i < vm.books.length; i++) {
        if (vm.books[i].id === updatedBook.id) {
          vm.books[i] = updatedBook;
          break;
        }
      }
    }

    function openBorrowModal(book) {
      vm.borrowTarget = book;
    }

    function closeBorrowModal() {
      vm.borrowTarget = null;
    }

    function handleBorrowed(updatedBook) {
      replaceBookInList(updatedBook);
      vm.borrowTarget = null;
    }
    function returnBook(book) {
      vm.busyBookId = book.id;
      vm.errorMessage = "";

      BookService.returnBook(book.id)
        .then(function (updatedBook) {
          replaceBookInList(updatedBook);
        })
        .catch(function (error) {
          vm.errorMessage = BookService.getErrorMessage(
            error,
            "Failed to return book.",
          );
        })
        .finally(function () {
          vm.busyBookId = null;
        });
    }

    function openDeleteModal(book) {
      vm.deleteTarget = book;
    }

    function closeDeleteModal() {
      vm.deleteTarget = null;
    }

    function handleDeleted(deletedBook) {
      vm.books = vm.books.filter(function (item) {
        return item.id !== deletedBook.id;
      });
      vm.deleteTarget = null;
    }
  }
})();
