(function () {
  "use strict";

  angular.module("libraryApp").component("borrowModal", {
    bindings: {
      book: "<",
      onClose: "&",
      onBorrowed: "&"
    },
    templateUrl: "views/partials/borrow-modal.html",
    controller: BorrowModalController
  });

  function BorrowModalController(BookService) {
    var $ctrl = this;

    $ctrl.borrowerName = "";
    $ctrl.validationError = "";
    $ctrl.saving = false;

    $ctrl.submit = submit;

    function submit() {
      var name = ($ctrl.borrowerName || "").trim();
      if (!name) {
        $ctrl.validationError = "Please enter the borrower's name.";
        return;
      }

      $ctrl.saving = true;
      $ctrl.validationError = "";

      BookService.borrow($ctrl.book.id, name)
        .then(function (updatedBook) {
          $ctrl.onBorrowed({ book: updatedBook });
        })
        .catch(function (error) {
          $ctrl.validationError = BookService.getErrorMessage(error, "Failed to borrow book.");
        })
        .finally(function () {
          $ctrl.saving = false;
        });
    }
  }
})();
