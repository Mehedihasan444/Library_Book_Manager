(function () {
  "use strict";

  angular
    .module("libraryApp")
    .factory("BookService", ["$http", "APP_CONFIG", BookService]);

  function BookService($http, APP_CONFIG) {
    var baseUrl = APP_CONFIG.apiBaseUrl + "/books";

    function unwrap(response) {
      return response.data.book;
    }

    function list(filters) {
      var params = {};
      if (filters && filters.search && filters.search.trim()) {
        params.search = filters.search.trim();
      }
      if (filters && filters.category) {
        params.category = filters.category;
      }
      if (filters && filters.status) {
        params.availability =
          filters.status === "Available" ? "available" : "borrowed";
      }
      if (filters && filters.sort) {
        params.sort = filters.sort;
        params.order = filters.order || "asc";
      }
      return $http.get(baseUrl, { params: params }).then(function (response) {
        return response.data.books;
      });
    }

    function getById(id) {
      return $http.get(baseUrl + "/" + id).then(unwrap);
    }

    function create(bookData) {
      return $http.post(baseUrl, bookData).then(unwrap);
    }

    function update(id, bookData) {
      return $http.put(baseUrl + "/" + id, bookData).then(unwrap);
    }

    function remove(id) {
      return $http.delete(baseUrl + "/" + id);
    }

    function borrow(id, borrowerName) {
      return $http
        .post(baseUrl + "/" + id + "/borrow", { borrower_name: borrowerName })
        .then(unwrap);
    }
    function returnBook(id) {
      return $http.post(baseUrl + "/" + id + "/return").then(unwrap);
    }

    function getErrorMessage(error, fallback) {
      if (error && error.data && error.data.error) {
        return error.data.error;
      }
      if (error && error.status <= 0) {
        return "Cannot connect to the API server. Make sure the backend is running.";
      }
      return fallback || "Something went wrong. Please try again.";
    }

    return {
      list: list,
      getById: getById,
      create: create,
      update: update,
      remove: remove,
      borrow: borrow,
      returnBook: returnBook,
      getErrorMessage: getErrorMessage,
    };
  }
})();
