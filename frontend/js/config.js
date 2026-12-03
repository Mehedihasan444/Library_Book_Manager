(function () {
  "use strict";

  angular.module("libraryApp").constant("APP_CONFIG", {
    apiBaseUrl: "http://localhost:5000/api",
    categories: ["Fiction", "Science", "History", "Technology", "Other"],
    statuses: ["Available", "Borrowed"],
    minPublishedYear: 1900
  });
})();
