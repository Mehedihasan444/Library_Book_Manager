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
    var latestLoadId = 0;

    vm.books = [];
    vm.categories = APP_CONFIG.categories;
    vm.statuses = APP_CONFIG.statuses;
    vm.filters = { search: "", category: "", status: "", sort: "", order: "asc" };
    vm.loading = false;
    vm.busyBookId = null;
    vm.errorMessage = "";
    vm.deleteTarget = null;
    vm.loadBooks = loadBooks;
    vm.applyFilters = applyFilters;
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
      var loadId = ++latestLoadId;
      vm.loading = true;
      vm.errorMessage = "";

      BookService.list(vm.filters)
        .then(function (books) {
          if (loadId !== latestLoadId) {
            return;
          }
          vm.books = books;
        })
        .catch(function (error) {
          if (loadId !== latestLoadId) {
            return;
          }
          vm.errorMessage = BookService.getErrorMessage(
            error,
            "Failed to load books.",
          );
        })
        .finally(function () {
          if (loadId === latestLoadId) {
            vm.loading = false;
          }
        });
    }

    function resetFilters() {
      vm.filters.search = "";
      vm.filters.category = "";
      vm.filters.status = "";
      vm.filters.sort = "";
      vm.filters.order = "asc";
      loadBooks();
    }

    function applyFilters() {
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
        return "↕";
      }
      return vm.filters.order === "asc" ? "▲" : "▼";
    }

    function clearError() {
      vm.errorMessage = "";
    }

    function openBorrowModal(book) {
      vm.borrowTarget = book;
    }

    function closeBorrowModal() {
      vm.borrowTarget = null;
    }

    function handleBorrowed() {
      vm.borrowTarget = null;
      loadBooks();
    }

    function returnBook(book) {
      vm.busyBookId = book.id;
      vm.errorMessage = "";

      BookService.returnBook(book.id)
        .then(function () {
          loadBooks();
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

    function handleDeleted() {
      vm.deleteTarget = null;
      loadBooks();
    }
  }
})();
