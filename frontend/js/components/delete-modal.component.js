(function () {
  "use strict";

  angular.module("libraryApp").component("deleteModal", {
    bindings: {
      book: "<",
      onClose: "&",
      onDeleted: "&"
    },
    templateUrl: "views/partials/delete-modal.html",
    controller: DeleteModalController
  });

  function DeleteModalController(BookService) {
    var $ctrl = this;

    $ctrl.errorMessage = "";
    $ctrl.deleting = false;

    $ctrl.confirmDelete = confirmDelete;

    function confirmDelete() {
      $ctrl.deleting = true;
      $ctrl.errorMessage = "";

      BookService.remove($ctrl.book.id)
        .then(function () {
          $ctrl.onDeleted({ book: $ctrl.book });
        })
        .catch(function (error) {
          $ctrl.errorMessage = BookService.getErrorMessage(error, "Failed to delete book.");
        })
        .finally(function () {
          $ctrl.deleting = false;
        });
    }
  }
})();
