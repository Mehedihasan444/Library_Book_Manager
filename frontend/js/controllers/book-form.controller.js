(function () {
  "use strict";

  angular
    .module("libraryApp")
    .controller("BookFormController", [
      "$location",
      "$routeParams",
      "APP_CONFIG",
      "BookService",
      BookFormController
    ]);

  function BookFormController($location, $routeParams, APP_CONFIG, BookService) {
    var vm = this;

    vm.isEdit = Boolean($routeParams.id);
    vm.categories = APP_CONFIG.categories;
    vm.minYear = APP_CONFIG.minPublishedYear;
    vm.maxYear = new Date().getFullYear();

    vm.book = {
      title: "",
      author: "",
      category: APP_CONFIG.categories[0],
      published_year: null
    };
    vm.loading = false;
    vm.saving = false;
    vm.errorMessage = "";

    vm.save = save;
    vm.clearError = clearError;

    if (vm.isEdit) {
      loadBook($routeParams.id);
    }

    function loadBook(id) {
      vm.loading = true;
      vm.errorMessage = "";

      BookService.getById(id)
        .then(function (book) {
          vm.book = {
            title: book.title,
            author: book.author,
            category: book.category || "Other",
            published_year: book.published_year
          };
        })
        .catch(function (error) {
          vm.errorMessage = BookService.getErrorMessage(error, "Could not load book details.");
        })
        .finally(function () {
          vm.loading = false;
        });
    }

    function clearError() {
      vm.errorMessage = "";
    }

    function buildPayload() {
      var yearValue = vm.book.published_year;
      if (yearValue === "" || yearValue === undefined) {
        yearValue = null;
      }

      return {
        title: (vm.book.title || "").trim(),
        author: (vm.book.author || "").trim(),
        category: vm.book.category || "Other",
        published_year: yearValue
      };
    }

    function save(form) {
      vm.errorMessage = "";
      if (form) {
        form.$setSubmitted();
        if (form.$invalid) {
          return;
        }
      }

      var payload = buildPayload();
      if (!payload.title || !payload.author) {
        vm.errorMessage = "Title and author are required.";
        return;
      }

      vm.saving = true;
      var request = vm.isEdit
        ? BookService.update($routeParams.id, payload)
        : BookService.create(payload);

      request
        .then(function () {
          $location.path("/books");
        })
        .catch(function (error) {
          vm.errorMessage = BookService.getErrorMessage(error, "Failed to save book.");
        })
        .finally(function () {
          vm.saving = false;
        });
    }
  }
})();
