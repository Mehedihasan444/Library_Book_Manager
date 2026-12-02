(function () {
  "use strict";

  angular.module("libraryApp").component("errorMessage", {
    bindings: {
      message: "<",
      onDismiss: "&"
    },
    template:
      '<div class="alert alert-danger alert-dismissible fade show" role="alert" ng-if="$ctrl.message">' +
      '  <span ng-bind="$ctrl.message"></span>' +
      '  <button type="button" class="btn-close" aria-label="Close" ng-click="$ctrl.onDismiss()"></button>' +
      "</div>"
  });
})();
