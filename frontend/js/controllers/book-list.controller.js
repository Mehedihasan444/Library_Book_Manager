(function () {
  "use strict";

  angular
    .module("libraryApp")
    .controller("BookListController", ["APP_CONFIG", "BookService", BookListController]);

  function BookListController(APP_CONFIG, BookService) {
    var vm = this;

    vm.books = [];
    vm.categories = APP_CONFIG.categories;
    vm.filters = { search: "", category: "", sort: "", order: "asc" };
    vm.loading = false;
    vm.errorMessage = "";

    vm.loadBooks = loadBooks;
    vm.applyFilters = loadBooks;
    vm.sortBy = sortBy;
    vm.getSortIndicator = getSortIndicator;
    vm.resetFilters = resetFilters;
    vm.clearError = clearError;
  

    loadBooks();

    function loadBooks() {
      vm.loading = true;
      vm.errorMessage = "";

      BookService.list(vm.filters)
        .then(function (books) {
          vm.books = books;
        })
        .catch(function (error) {
          vm.errorMessage = BookService.getErrorMessage(error, "Failed to load books.");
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



  }
})();
