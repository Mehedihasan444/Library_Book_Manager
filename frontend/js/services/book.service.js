(function () {
  "use strict";

  angular.module("libraryApp").factory("BookService", ["$http", "APP_CONFIG", BookService]);

  function BookService($http, APP_CONFIG) {
    var baseUrl = APP_CONFIG.apiBaseUrl + "/books";

    function list(filters) {
      var params = {};
      if (filters && filters.search && filters.search.trim()) {
        params.search = filters.search.trim();
      }
      if (filters && filters.category) {
        params.category = filters.category;
      }
      if (filters && filters.sort) {
        params.sort = filters.sort;
        params.order = filters.order || "asc";
      }
      return $http.get(baseUrl, { params: params }).then(function (response) {
        return response.data.books;
      });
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
      getErrorMessage: getErrorMessage
    };
  }
})();
