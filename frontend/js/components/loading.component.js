(function () {
  "use strict";

  angular.module("libraryApp").component("loadingIndicator", {
    bindings: {
      show: "<",
      message: "@"
    },
    template:
      '<div class="d-flex align-items-center justify-content-center py-4" ng-if="$ctrl.show">' +
      '  <div class="spinner-border text-primary me-2" role="status" aria-hidden="true"></div>' +
      '  <span class="text-muted" ng-bind="$ctrl.message || \'Loading...\'"></span>' +
      "</div>"
  });
})();
